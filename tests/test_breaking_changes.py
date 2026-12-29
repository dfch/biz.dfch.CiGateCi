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

import platform
import re
import shutil
import socket
import subprocess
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
