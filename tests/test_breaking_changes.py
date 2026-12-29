# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""breaking-changes: the SpecMgrDemo policy on fixture git repositories (feat-6, task
150.120; REQ-008). The offline tests run the gate with a stub of oasdiff through the
OASDIFF_BIN seam (the OSV_SCANNER_BIN pattern of the vuln-scan tests): the stub reports
the one fixture breaking change, and with an --err-ignore file that contains the change
text it reports no change (the matching of oasdiff, for one change). The real run
download the checksummed oasdiff of tools/versions.env and runs behind the toolchain
skip marker: it verifies the install, the breaking detection, the ignore entry, the
version bump and the stale-entry warning in one repository."""

import hashlib
import io
import platform
import re
import shutil
import socket
import subprocess
import tarfile
import tempfile
from pathlib import Path

import pytest

from _lib import EXIT_ERROR, EXIT_FAIL, EXIT_PASS, GateError

import breaking_changes

# The fixture breaking change (the stub reports it; the severity file names its rule).
CHANGE_TEXT = "removed the required property `value` from the response with the `200` status"
SUGGESTED_LINE = f"GET /greeting {CHANGE_TEXT}"

CONTRACT_BASE = """openapi: 3.0.3
info:
  title: greeting
  version: "1.0.0"
paths:
  /greeting:
    get:
      responses:
        '200':
          description: ok
          content:
            application/json:
              schema:
                type: object
                required: [value]
                properties:
                  value:
                    type: string
"""

# The breaking revision of the base: the required response property is gone (the rule
# response-required-property-removed of the severity file).
CONTRACT_BROKEN = CONTRACT_BASE.replace("                required: [value]\n", "").replace(
    "                properties:\n                  value:\n                    type: string\n", ""
)
CONTRACT_NEW_VERSION = CONTRACT_BASE.replace('version: "1.0.0"', 'version: "2.0.0"')

SEVERITY_LEVELS = """response-required-property-removed err
response-optional-property-removed err
"""

STUB_BREAKING = f"""#!/usr/bin/env bash
# The stub of oasdiff for the breaking-changes tests: it reports the one fixture
# breaking change; with an --err-ignore file that contains the change text it reports
# no change (the matching of oasdiff, for one change).
ignore=""
args=("$@")
for i in "${{!args[@]}}"; do
  if [[ "${{args[$i]}}" == "--err-ignore" ]]; then ignore="${{args[$((i + 1))]}}"; fi
done
if [[ -n "$ignore" ]] && grep -qF '{CHANGE_TEXT}' "$ignore"; then
  echo "[]"
  exit 0
fi
cat <<'JSON'
[{{"id":"response-required-property-removed","level":3,"operation":"GET","path":"/greeting","text":"{CHANGE_TEXT}"}}]
JSON
exit 1
"""

STUB_CLEAN = """#!/usr/bin/env bash
echo "[]"
exit 0
"""


def host_reachable(host: str, port: int = 443) -> bool:
    """True when host:port answers (the toolchain install needs the network)."""
    try:
        with socket.create_connection((host, port), timeout=3):
            return True
    except OSError:
        return False


def git(*args, cwd):
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True)


def stub_oasdiff(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, stub: str) -> Path:
    """Write the stub and point OASDIFF_BIN at it."""
    path = tmp_path / "stub-oasdiff"
    path.write_text(stub, encoding="utf-8")
    path.chmod(0o755)
    monkeypatch.setenv("OASDIFF_BIN", str(path))
    return path


def repo(
    tmp_path: Path,
    *,
    base_contract: str | None = CONTRACT_BASE,
    head_contract: str | None = CONTRACT_BASE,
    ignore: str | None = None,
    delete_head: bool = False,
) -> Path:
    """A fixture git repository: the dev branch carries the base contract, the feature
    branch (HEAD) the head contract (or deletes it). The gate runs with --base dev."""
    root = tmp_path / "repo"
    (root / "contracts").mkdir(parents=True)
    (root / "tools" / "breaking").mkdir(parents=True)
    (root / "tools" / "breaking" / "oasdiff-severity-levels.txt").write_text(SEVERITY_LEVELS, encoding="utf-8")
    git("init", "-q", "-b", "dev", cwd=root)
    git("config", "user.email", "t@t", cwd=root)
    git("config", "user.name", "t", cwd=root)
    (root / "README.md").write_text("# fixture\n", encoding="utf-8")
    if base_contract is not None:
        (root / "contracts" / "openapi.yaml").write_text(base_contract, encoding="utf-8")
    git("add", "-A", cwd=root)
    git("commit", "-qm", "chore: the base", cwd=root)
    git("checkout", "-q", "-b", "feature", cwd=root)
    if delete_head:
        (root / "contracts" / "openapi.yaml").unlink()
    elif head_contract is not None:
        (root / "contracts" / "openapi.yaml").write_text(head_contract, encoding="utf-8")
    if ignore is not None:
        (root / "tools" / "breaking" / "breaking-changes-ignore.txt").write_text(ignore, encoding="utf-8")
    git("add", "-A", cwd=root)
    git("commit", "--allow-empty", "-qm", "feat: the head", cwd=root)
    return root


def run_gate(root: Path, *extra: str) -> int:
    return breaking_changes.main(["--root", str(root), "--base", "dev", *extra])


# --- the vacuous and the structural cases (offline, the stub is never reached) ------------


def test_no_contract_passes_vacuously(tmp_path, monkeypatch, capsys):
    # This repository carries no contract: the gate passes with an informational line.
    root = repo(tmp_path, base_contract=None, head_contract=None)
    stub_oasdiff(tmp_path, monkeypatch, STUB_CLEAN)
    assert run_gate(root) == EXIT_PASS
    assert "carries no contracts/openapi.yaml" in capsys.readouterr().out


def test_pull_request_adds_the_contract_passes(tmp_path, monkeypatch):
    root = repo(tmp_path, base_contract=None, head_contract=CONTRACT_BASE)
    stub_oasdiff(tmp_path, monkeypatch, STUB_CLEAN)
    assert run_gate(root) == EXIT_PASS


def test_deleted_contract_stops(tmp_path, monkeypatch):
    root = repo(tmp_path, delete_head=True)
    stub_oasdiff(tmp_path, monkeypatch, STUB_CLEAN)
    assert run_gate(root) == EXIT_FAIL


def test_missing_base_is_an_error(tmp_path, monkeypatch):
    root = repo(tmp_path)
    stub_oasdiff(tmp_path, monkeypatch, STUB_CLEAN)
    with pytest.raises(GateError, match="does not exist"):
        breaking_changes.main(["--root", str(root), "--base", "origin/nope"])


def test_usage(tmp_path):
    assert breaking_changes.main(["--bogus"]) == EXIT_ERROR


# --- the comparison (offline, the stub reports the one fixture breaking change) -----------


def test_no_breaking_change_passes(tmp_path, monkeypatch):
    root = repo(tmp_path, ignore="# no entries\n")
    stub_oasdiff(tmp_path, monkeypatch, STUB_CLEAN)
    assert run_gate(root) == EXIT_PASS


def test_breaking_change_without_entry_stops(tmp_path, monkeypatch, capsys):
    root = repo(tmp_path, ignore="# no entries\n")
    stub_oasdiff(tmp_path, monkeypatch, STUB_BREAKING)
    assert run_gate(root) == EXIT_FAIL
    out = capsys.readouterr().out
    assert SUGGESTED_LINE in out  # the message names the line the owner can add


def test_breaking_change_with_entry_and_version_bump_passes(tmp_path, monkeypatch):
    root = repo(
        tmp_path,
        head_contract=CONTRACT_NEW_VERSION,
        ignore=f"{SUGGESTED_LINE} | The field moves | #123 | 2.0.0\n",
    )
    stub_oasdiff(tmp_path, monkeypatch, STUB_BREAKING)
    assert run_gate(root) == EXIT_PASS


def test_breaking_change_with_entry_without_version_bump_stops(tmp_path, monkeypatch, capsys):
    root = repo(tmp_path, ignore=f"{SUGGESTED_LINE} | The field moves | #123 | 2.0.0\n")
    stub_oasdiff(tmp_path, monkeypatch, STUB_BREAKING)
    assert run_gate(root) == EXIT_FAIL
    assert "the version does not go up" in capsys.readouterr().out


def test_stale_entry_warns_and_passes(tmp_path, monkeypatch, capsys):
    root = repo(tmp_path, ignore="POST /other removed something | The cause | #1 | 2.0.0\n")
    stub_oasdiff(tmp_path, monkeypatch, STUB_CLEAN)
    assert run_gate(root) == EXIT_PASS
    assert "WARNING" in capsys.readouterr().out


def test_wrong_ignore_file_stops(tmp_path, monkeypatch):
    root = repo(tmp_path, ignore="not an entry\n")
    stub_oasdiff(tmp_path, monkeypatch, STUB_CLEAN)
    assert run_gate(root) == EXIT_FAIL


def test_missing_ignore_file_is_an_error(tmp_path, monkeypatch):
    root = repo(tmp_path, ignore="# no entries\n")
    (root / "tools" / "breaking" / "breaking-changes-ignore.txt").unlink()
    stub_oasdiff(tmp_path, monkeypatch, STUB_CLEAN)
    with pytest.raises(GateError, match="ignore file does not exist"):
        run_gate(root)


def test_missing_severity_file_is_an_error(tmp_path, monkeypatch):
    root = repo(tmp_path, ignore="# no entries\n")
    (root / "tools" / "breaking" / "oasdiff-severity-levels.txt").unlink()
    stub_oasdiff(tmp_path, monkeypatch, STUB_CLEAN)
    with pytest.raises(GateError, match="severity levels file does not exist"):
        run_gate(root)


# --- the policy units (the SpecMgrDemo rules, ported) --------------------------------------


@pytest.mark.parametrize(
    "left,right,expected",
    [
        ("1.0.0", "1.0.0", 0),
        ("1.0.0", "1.0.1", -1),
        ("1.0.0", "2.0.0", -1),
        ("2.0.0", "1.9.9", 1),
        ("1.0.0", "1.0.0-rc.1", 1),  # a release is higher than its pre-release
        ("1.0.0-rc.1", "1.0.0-rc.2", -1),
        ("0.1.0", "0.2.0", -1),
    ],
)
def test_compare_semver(left, right, expected):
    assert (
        breaking_changes.compare_semver(breaking_changes.parse_semver(left), breaking_changes.parse_semver(right))
        == expected
    )


@pytest.mark.parametrize(
    "base,new,met",
    [
        ("0.1.0", "0.2.0", True),  # base 0: the second number goes up
        ("0.1.0", "0.1.1", False),  # base 0: the patch is not enough
        ("0.1.0", "1.0.0", True),
        ("1.4.2", "2.0.0", True),  # base 1: the first number goes up
        ("1.4.2", "1.5.0", False),
        ("1.4.2", "1.4.3", False),
    ],
)
def test_version_goes_up(base, new, met):
    result, _reason = breaking_changes.version_goes_up(
        breaking_changes.parse_semver(base), breaking_changes.parse_semver(new)
    )
    assert result is met


def test_parse_ignore_file(tmp_path):
    path = tmp_path / "ignore.txt"
    path.write_text(
        f"# comment\n\n{SUGGESTED_LINE} | The cause | #123 | 0.2.0\n",
        encoding="utf-8",
    )
    entries, problems = breaking_changes.parse_ignore_file(path)
    assert problems == []
    assert len(entries) == 1
    assert entries[0].change == SUGGESTED_LINE
    assert entries[0].issue == "#123"


def test_parse_ignore_file_bad_line(tmp_path):
    path = tmp_path / "ignore.txt"
    path.write_text(f"{SUGGESTED_LINE} | only two items\n", encoding="utf-8")
    _, problems = breaking_changes.parse_ignore_file(path)
    assert len(problems) == 1


# --- the real run (the checksummed download of this machine, behind the skip marker) ------

requires_oasdiff = pytest.mark.skipif(
    platform.system() != "Linux" or platform.machine() != "x86_64" or not host_reachable("github.com"),
    reason="the oasdiff download needs Linux x86_64 and GitHub (the gate runs the checksummed download)",
)


@requires_oasdiff
def test_real_oasdiff_run(tmp_path, capsys):
    """One repository, three scenarios: the breaking change, the accepted change, the stale entry."""
    root = repo(tmp_path, head_contract=CONTRACT_BROKEN, ignore="# no entries\n")
    # The gate installs the oasdiff of tools/versions.env: the fixture repository
    # carries the versions file of this repository (the real pin).
    shutil.copy(Path(__file__).resolve().parents[1] / "tools" / "versions.env", root / "tools" / "versions.env")
    # The first run: a breaking change with no entry stops the gate, and the message
    # names the line the owner can add (the install runs the checksummed download).
    assert run_gate(root) == EXIT_FAIL
    out = capsys.readouterr().out
    match = re.search(r"STOP breaking change that no entry ignores: (.+) \[[^\]]+\]", out)
    assert match, out
    suggested = match.group(1)
    assert "removed the required property" in suggested

    # The owner accepts the change: the ignore entry and the higher version (the base
    # is 1.0.0, so the first number must go up).
    ignore = root / "tools" / "breaking" / "breaking-changes-ignore.txt"
    ignore.write_text(f"{suggested} | The field moves to the new member | #123 | 2.0.0\n", encoding="utf-8")
    contract = root / "contracts" / "openapi.yaml"
    contract.write_text(
        contract.read_text(encoding="utf-8").replace('version: "1.0.0"', 'version: "2.0.0"'), encoding="utf-8"
    )
    git("add", "-A", cwd=root)
    git("commit", "-qm", "feat: accept the change", cwd=root)
    assert run_gate(root) == EXIT_PASS
    out = capsys.readouterr().out
    assert "goes from 1.0.0 to 2.0.0" in out

    # An entry that matches no change is a warning, not a stop.
    ignore.write_text(
        ignore.read_text(encoding="utf-8") + "POST /other removed something | The cause | #2 | 2.0.0\n",
        encoding="utf-8",
    )
    git("add", "-A", cwd=root)
    git("commit", "-qm", "docs: the stale entry", cwd=root)
    assert run_gate(root) == EXIT_PASS
    assert "WARNING" in capsys.readouterr().out


# --- the all-entries consistency: identities, not counts (the G3 fix, offline) --------------

CHANGE_A_TEXT = "removed property `alpha` from the response"
CHANGE_B_TEXT = "removed property `beta` from the response"

# The stub of the G3 test: the contents of the --err-ignore file decide the report (the
# matching of oasdiff, for the fixture changes). The per-entry runs agree; the
# all-entries run reports a DIFFERENT change with the SAME count - the old count check
# passed it, the identity check of decision D31 stops the gate. (The JSON of one report
# spans lines - JSON whitespace between tokens is insignificant, json.loads reads it.)
STUB_IDENTITY = f"""#!/usr/bin/env bash
ignore=""
args=("$@")
for i in "${{!args[@]}}"; do
  if [[ "${{args[$i]}}" == "--err-ignore" ]]; then ignore="${{args[$((i + 1))]}}"; fi
done
emit_both() {{
  cat <<'JSON'
[{{"id":"id-a","level":3,"operation":"GET","path":"/a","text":"{CHANGE_A_TEXT}"}},
{{"id":"id-b","level":3,"operation":"GET","path":"/b","text":"{CHANGE_B_TEXT}"}}]
JSON
}}
emit_a() {{
  cat <<'JSON'
[{{"id":"id-a","level":3,"operation":"GET","path":"/a","text":"{CHANGE_A_TEXT}"}}]
JSON
}}
emit_b() {{
  cat <<'JSON'
[{{"id":"id-b","level":3,"operation":"GET","path":"/b","text":"{CHANGE_B_TEXT}"}}]
JSON
}}
if [[ -z "$ignore" ]]; then
  emit_both
  exit 1
fi
has_a=$(grep -cF '{CHANGE_A_TEXT}' "$ignore")
has_b2=$(grep -cF 'removed something' "$ignore")
if [[ "$has_a" == "1" && "$has_b2" == "0" ]]; then
  emit_b
elif [[ "$has_a" == "0" && "$has_b2" == "1" ]]; then
  emit_both
else
  # The all-entries run: the (inconsistent) stub reports A instead of B - the same count,
  # a different identity.
  emit_a
fi
exit 1
"""


def test_all_entries_consistency_compares_identities(tmp_path, monkeypatch):
    # G3 (decision D31): the all-entries run must agree with the per-entry check by
    # IDENTITY (the change), not by count: the stub reports a different change with the
    # same count in the all-entries run, and the gate stops (exit 2).
    entry_a = f"GET /a {CHANGE_A_TEXT} | The alpha field moves | #1 | 2.0.0"
    entry_b2 = "POST /other removed something | The cause | #2 | 2.0.0"
    root = repo(tmp_path, ignore=f"{entry_a}\n{entry_b2}\n")
    stub_oasdiff(tmp_path, monkeypatch, STUB_IDENTITY)
    with pytest.raises(GateError, match="does not agree"):
        run_gate(root)


# --- the fail-closed branches of the oasdiff install (the C2 seam, offline) -----------------

requires_linux_x86_64 = pytest.mark.skipif(
    platform.system() != "Linux" or platform.machine() != "x86_64",
    reason="the oasdiff install checks the platform (the pin is for Linux x86_64)",
)

OASDIFF_PIN = "1.35.0"

OASDIFF_STUB = """#!/usr/bin/env bash
if [[ "$1" == "--version" ]]; then
  echo "__LINE__"
  exit 0
fi
exit 0
"""


def oasdiff_content(version_line: str | None = None) -> bytes:
    """The fixture oasdiff archive: the stub binary at the root of the tar.gz."""
    line = version_line if version_line is not None else f"oasdiff version {OASDIFF_PIN}"
    stub = OASDIFF_STUB.replace("__LINE__", line).encode("utf-8")
    buffer = io.BytesIO()
    with tempfile.NamedTemporaryFile() as handle:  # the tarfile add path (no attribute assignment)
        handle.write(stub)
        handle.flush()
        with tarfile.open(fileobj=buffer, mode="w:gz") as tar:
            tar.add(handle.name, arcname="oasdiff")
    return buffer.getvalue()


def fake_download(content: bytes, *, error: Exception | None = None):
    """A download stub: it writes `content` to the destination, or raises `error`."""

    def download(url: str, destination: Path) -> None:
        if error is not None:
            raise error
        destination.write_bytes(content)

    return download


def oasdiff_repo(tmp_path: Path, checksum: str) -> Path:
    """A scratch root with the oasdiff pins (the version of the test, the given checksum)."""
    root = tmp_path / "root"
    (root / "tools").mkdir(parents=True)
    (root / "tools" / "versions.env").write_text(
        f"OASDIFF_VERSION={OASDIFF_PIN}\nOASDIFF_SHA256={checksum}\n", encoding="utf-8"
    )
    return root


@requires_linux_x86_64
def test_oasdiff_download_with_wrong_checksum_is_an_error(tmp_path, monkeypatch):
    # C2: the fail-closed branch of the checksummed download - a wrong checksum stops.
    root = oasdiff_repo(tmp_path, "a" * 64)
    monkeypatch.setattr(breaking_changes, "download", fake_download(b"not the archive"))
    with pytest.raises(GateError, match="sha256 of the oasdiff download"):
        breaking_changes.install_oasdiff(root)


@requires_linux_x86_64
def test_oasdiff_download_with_wrong_version_line_is_an_error(tmp_path, monkeypatch):
    # C2: the binary of another version stops the gate and the failed install leaves no cache.
    content = oasdiff_content(version_line="oasdiff version 9.9.9 (wrong)")
    root = oasdiff_repo(tmp_path, hashlib.sha256(content).hexdigest())
    monkeypatch.setattr(breaking_changes, "download", fake_download(content))
    with pytest.raises(GateError, match="says 'oasdiff version 9.9.9"):
        breaking_changes.install_oasdiff(root)
    assert not (root / "build" / "tools" / f"oasdiff-{OASDIFF_PIN}").exists()


@requires_linux_x86_64
def test_oasdiff_download_oserror_is_an_error(tmp_path, monkeypatch):
    # A2: a plain OSError during the download is the same operational failure (GateError).
    root = oasdiff_repo(tmp_path, "a" * 64)
    monkeypatch.setattr(breaking_changes, "download", fake_download(b"", error=OSError("Network is unreachable")))
    with pytest.raises(GateError, match="the download of oasdiff failed"):
        breaking_changes.install_oasdiff(root)


@requires_linux_x86_64
def test_oasdiff_stale_cache_is_replaced_by_a_new_download(tmp_path, monkeypatch):
    # C2: a stale cache entry (a binary whose marker is not the pin) is replaced.
    content = oasdiff_content()
    root = oasdiff_repo(tmp_path, hashlib.sha256(content).hexdigest())
    home = root / "build" / "tools" / f"oasdiff-{OASDIFF_PIN}"
    home.mkdir(parents=True)
    (home / "oasdiff").write_text("#!/usr/bin/env bash\nexit 0\n", encoding="utf-8")
    (home / "oasdiff").chmod(0o755)
    (home / ".sha256").write_text("stale\n", encoding="utf-8")
    monkeypatch.setattr(breaking_changes, "download", fake_download(content))
    binary = breaking_changes.install_oasdiff(root)
    assert binary.is_file()
    assert (home / ".sha256").read_text(encoding="utf-8").strip() == hashlib.sha256(content).hexdigest()


@requires_linux_x86_64
def test_oasdiff_reuse_of_the_pinned_cache_needs_no_download(tmp_path, monkeypatch):
    # The reuse happy path: the pinned marker AND the pinned version line -> no download.
    content = oasdiff_content()
    root = oasdiff_repo(tmp_path, hashlib.sha256(content).hexdigest())
    home = root / "build" / "tools" / f"oasdiff-{OASDIFF_PIN}"
    home.mkdir(parents=True)
    binary = home / "oasdiff"
    with tarfile.open(fileobj=io.BytesIO(content), mode="r:gz") as tar:
        tar.extract(binary.name, home, filter="data")
    binary.chmod(0o755)
    (home / ".sha256").write_text(hashlib.sha256(content).hexdigest() + "\n", encoding="utf-8")

    def no_download(url: str, destination: Path) -> None:
        raise AssertionError("the download must not run when the cache is the pin")

    monkeypatch.setattr(breaking_changes, "download", no_download)
    assert breaking_changes.install_oasdiff(root) == binary
