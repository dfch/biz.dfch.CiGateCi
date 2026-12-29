# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""vuln-scan: the SpecMgrDemo level gate and the fail-closed contract on fixture trees
(feat-6-gate-improvement-1-2-0, task 120.110; ACC-002).

The tests run offline: the level gate is a pure decision over the fixture reports and
baselines (tests/fixtures/vuln-scan/), and the tool run is exercised with a stub of
OSV-Scanner through the OSV_SCANNER_BIN seam of the gate. The gate fails closed: every
stop is exit code 1, never 2 - the deviation of the house 0/1/2 contract that REQ-002
pins (the script docstring names it)."""

import hashlib
import platform
import shutil
from pathlib import Path

import pytest

from _lib import EXIT_FAIL, EXIT_PASS

import vuln_scan

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "vuln-scan"
REPORTS = FIXTURES / "reports"
BASELINES = FIXTURES / "baselines"
ROOT = FIXTURES / "root"

STUB = """#!/usr/bin/env bash
# The stub of OSV-Scanner for the vuln-scan tests: it copies the report of STUB_REPORT
# to the file given with --output-file and exits with STUB_EXIT.
args=("$@")
for i in "${!args[@]}"; do
  if [[ "${args[$i]}" == "--output-file" ]]; then
    cp "${STUB_REPORT}" "${args[$((i + 1))]}"
  fi
done
exit "${STUB_EXIT}"
"""


def stub_scanner(tmp_path: Path, report: Path, exit_code: int, monkeypatch: pytest.MonkeyPatch) -> None:
    """Point the gate at the stub: the binary, the report it writes, its exit code."""
    stub = tmp_path / "stub-osv-scanner"
    stub.write_text(STUB, encoding="utf-8")
    stub.chmod(0o755)
    monkeypatch.setenv("OSV_SCANNER_BIN", str(stub))
    monkeypatch.setenv("STUB_REPORT", str(report))
    monkeypatch.setenv("STUB_EXIT", str(exit_code))


def copy_root(tmp_path: Path) -> Path:
    """Copy the fixture root (the SBOM and the empty baseline) to the test tmp dir.

    The SBOM fixture is a committed file (sbom-fixture.cdx.json in the root): the
    build/sbom/ layout the gate reads is the generated output of the sbom recipe
    (gitignored - the unanchored build/ rule), so the copy materializes the fixture
    into build/sbom/ (the CI hermeticity fix, issue #6: the tests never depend on
    untracked files; a fresh checkout runs the suite exactly as this one).
    """
    root = tmp_path / "root"
    shutil.copytree(ROOT, root)
    target = root / "build" / "sbom"
    target.mkdir(parents=True)
    shutil.move(root / "sbom-fixture.cdx.json", target / "qs.cdx.json")
    return root


def test_level_gate_clean():
    assert vuln_scan.level_gate(BASELINES / "empty.txt", [REPORTS / "clean.json"]) == EXIT_PASS


def test_level_gate_baseline_finding_passes(capsys):
    assert vuln_scan.level_gate(BASELINES / "qs.txt", [REPORTS / "qs-medium.json"]) == EXIT_PASS
    assert "baseline" in capsys.readouterr().out


def test_level_gate_new_finding_stops():
    assert vuln_scan.level_gate(BASELINES / "empty.txt", [REPORTS / "new-medium.json"]) == EXIT_FAIL


def test_level_gate_critical_stops():
    assert vuln_scan.level_gate(BASELINES / "empty.txt", [REPORTS / "critical.json"]) == EXIT_FAIL


def test_level_gate_critical_in_baseline_is_a_feature_error(capsys):
    # A baseline line of a Critical finding is an error of the feature: the gate stops.
    assert vuln_scan.level_gate(BASELINES / "critical.txt", [REPORTS / "critical.json"]) == EXIT_FAIL
    assert "ERROR OF THE FEATURE" in capsys.readouterr().err


def test_level_gate_high_stops():
    assert vuln_scan.level_gate(BASELINES / "empty.txt", [REPORTS / "high.json"]) == EXIT_FAIL


def test_level_gate_stale_baseline_line_warns(capsys):
    assert vuln_scan.level_gate(BASELINES / "qs.txt", [REPORTS / "clean.json"]) == EXIT_PASS
    assert "WARNING" in capsys.readouterr().err


def test_level_gate_uncovered_vulnerability_stops():
    # A vulnerability that no group names: the gate would not see it, so it stops.
    with pytest.raises(vuln_scan.ScanError):
        vuln_scan.level_gate(BASELINES / "empty.txt", [REPORTS / "uncovered.json"])


def test_level_gate_bad_baseline_line_stops():
    with pytest.raises(vuln_scan.ScanError):
        vuln_scan.level_gate(BASELINES / "bad.txt", [REPORTS / "clean.json"])


def test_level_gate_duplicate_baseline_line_stops():
    with pytest.raises(vuln_scan.ScanError):
        vuln_scan.level_gate(BASELINES / "dup.txt", [REPORTS / "clean.json"])


def test_main_clean_run_passes(tmp_path, monkeypatch):
    stub_scanner(tmp_path, REPORTS / "clean.json", 0, monkeypatch)
    assert vuln_scan.main(["--root", str(copy_root(tmp_path))]) == EXIT_PASS


def test_main_finding_in_baseline_passes(tmp_path, monkeypatch):
    root = copy_root(tmp_path)
    shutil.copyfile(BASELINES / "qs.txt", root / "tools" / "security" / "osv-baseline.txt")
    stub_scanner(tmp_path, REPORTS / "qs-medium.json", 1, monkeypatch)
    assert vuln_scan.main(["--root", str(root)]) == EXIT_PASS


def test_main_new_finding_stops(tmp_path, monkeypatch):
    stub_scanner(tmp_path, REPORTS / "new-medium.json", 1, monkeypatch)
    assert vuln_scan.main(["--root", str(copy_root(tmp_path))]) == EXIT_FAIL


def test_main_tool_failure_stops(tmp_path, monkeypatch, capfd):
    # OSV-Scanner exit code 127 (no network, for example): a failure of the tool, not a finding.
    stub_scanner(tmp_path, REPORTS / "clean.json", 127, monkeypatch)
    assert vuln_scan.main(["--root", str(copy_root(tmp_path))]) == EXIT_FAIL
    assert "FAILURE OF THE TOOL" in capfd.readouterr().err


def test_main_missing_sbom_stops(tmp_path):
    root = tmp_path / "root"
    (root / "tools" / "security").mkdir(parents=True)
    shutil.copyfile(BASELINES / "empty.txt", root / "tools" / "security" / "osv-baseline.txt")
    assert vuln_scan.main(["--root", str(root)]) == EXIT_FAIL


def test_main_missing_baseline_stops(tmp_path):
    root = tmp_path / "root"
    (root / "build" / "sbom").mkdir(parents=True)
    shutil.copyfile(ROOT / "sbom-fixture.cdx.json", root / "build" / "sbom" / "qs.cdx.json")
    assert vuln_scan.main(["--root", str(root)]) == EXIT_FAIL


def test_main_bad_binary_stops(tmp_path, monkeypatch):
    monkeypatch.setenv("OSV_SCANNER_BIN", str(tmp_path / "missing-binary"))
    assert vuln_scan.main(["--root", str(copy_root(tmp_path))]) == EXIT_FAIL


def test_main_usage_stops_with_one(tmp_path):
    # The fail-closed contract: even a usage error exits 1, never 2.
    assert vuln_scan.main(["--bogus"]) == EXIT_FAIL


# --- the fail-closed branches of the OSV-Scanner install (the C2 seam, offline) -------------
#
# The C2 rule (review fix): the fail-closed branches of the four download installers run
# offline through the download seam (the module-level download function of each gate): a
# wrong checksum, a wrong version line, a stale cache and a download OSError stop the
# gate - the vuln-scan contract is the fail-closed exit 1 (ScanError), the deviation of
# the house 0/1/2 contract that REQ-002 pins.


requires_linux_x86_64 = pytest.mark.skipif(
    platform.system() != "Linux" or platform.machine() != "x86_64",
    reason="the OSV-Scanner install checks the platform (the pin is for Linux x86_64)",
)

SCANNER_PIN = "2.8.1"

SCANNER_STUB = """#!/usr/bin/env bash
if [[ "$1" == "--version" ]]; then
  echo "__LINE__"
  exit 0
fi
exit 0
"""


def scanner_content(version_line: str | None = None) -> bytes:
    """The fixture OSV-Scanner binary: it answers --version with the version line."""
    line = version_line if version_line is not None else f"osv-scanner version: {SCANNER_PIN}"
    return SCANNER_STUB.replace("__LINE__", line).encode("utf-8")


def fake_download(content: bytes, *, error: Exception | None = None):
    """A download stub: it writes `content` to the destination, or raises `error`."""

    def download(url: str, destination: Path) -> None:
        if error is not None:
            raise error
        destination.write_bytes(content)

    return download


def scanner_repo(tmp_path: Path, checksum: str) -> Path:
    """A scratch root with the OSV-Scanner pins (the version of the test, the given checksum)."""
    root = tmp_path / "root"
    (root / "tools").mkdir(parents=True)
    (root / "tools" / "versions.env").write_text(
        f"OSV_SCANNER_VERSION={SCANNER_PIN}\nOSV_SCANNER_SHA256={checksum}\n", encoding="utf-8"
    )
    return root


@requires_linux_x86_64
def test_scanner_download_with_wrong_checksum_is_an_error(tmp_path, monkeypatch):
    # C2: the fail-closed branch of the checksummed download - a wrong checksum stops (1).
    root = scanner_repo(tmp_path, "a" * 64)
    monkeypatch.setattr(vuln_scan, "download", fake_download(b"not the binary"))
    with pytest.raises(vuln_scan.ScanError, match="sha256 of the OSV-Scanner download"):
        vuln_scan.install_scanner(root)


@requires_linux_x86_64
def test_scanner_download_with_wrong_version_line_is_an_error(tmp_path, monkeypatch):
    # C2: the binary of another version stops the gate and the failed install leaves no cache.
    content = scanner_content(version_line="osv-scanner version: 9.9.9 (wrong)")
    root = scanner_repo(tmp_path, hashlib.sha256(content).hexdigest())
    monkeypatch.setattr(vuln_scan, "download", fake_download(content))
    with pytest.raises(vuln_scan.ScanError, match="says 'osv-scanner version: 9.9.9"):
        vuln_scan.install_scanner(root)
    assert not (root / "build" / "tools" / f"osv-scanner-{SCANNER_PIN}").exists()


@requires_linux_x86_64
def test_scanner_download_oserror_is_an_error(tmp_path, monkeypatch):
    # A2: a plain OSError during the download is the same operational stop (ScanError, 1).
    root = scanner_repo(tmp_path, "a" * 64)
    monkeypatch.setattr(vuln_scan, "download", fake_download(b"", error=OSError("Network is unreachable")))
    with pytest.raises(vuln_scan.ScanError, match="the download of OSV-Scanner failed"):
        vuln_scan.install_scanner(root)


@requires_linux_x86_64
def test_scanner_stale_cache_is_replaced_by_a_new_download(tmp_path, monkeypatch):
    # C2: a stale cache entry (a binary of another checksum) is replaced.
    content = scanner_content()
    root = scanner_repo(tmp_path, hashlib.sha256(content).hexdigest())
    target = root / "build" / "tools" / f"osv-scanner-{SCANNER_PIN}"
    target.mkdir(parents=True)
    stale = target / "osv-scanner"
    stale.write_text("#!/usr/bin/env bash\nexit 0\n", encoding="utf-8")
    stale.chmod(0o755)
    monkeypatch.setattr(vuln_scan, "download", fake_download(content))
    binary = vuln_scan.install_scanner(root)
    assert binary.is_file()
    assert vuln_scan.sha256_file(binary) == hashlib.sha256(content).hexdigest()


@requires_linux_x86_64
def test_scanner_reuse_of_the_pinned_binary_needs_no_download(tmp_path, monkeypatch):
    # The reuse happy path: the pinned sha256 AND the pinned version line -> no download.
    content = scanner_content()
    root = scanner_repo(tmp_path, hashlib.sha256(content).hexdigest())
    target = root / "build" / "tools" / f"osv-scanner-{SCANNER_PIN}"
    target.mkdir(parents=True)
    binary = target / "osv-scanner"
    binary.write_bytes(content)
    binary.chmod(0o755)

    def no_download(url: str, destination: Path) -> None:
        raise AssertionError("the download must not run when the cache is the pin")

    monkeypatch.setattr(vuln_scan, "download", no_download)
    assert vuln_scan.install_scanner(root) == binary
