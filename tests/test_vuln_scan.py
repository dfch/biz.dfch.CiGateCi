# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""vuln-scan: the SpecMgrDemo level gate and the fail-closed contract on fixture trees
(feat-6-gate-improvement-1-2-0, task 120.110; ACC-002).

The tests run offline: the level gate is a pure decision over the fixture reports and
baselines (tests/fixtures/vuln-scan/), and the tool run is exercised with a stub of
OSV-Scanner through the OSV_SCANNER_BIN seam of the gate. The gate fails closed: every
stop is exit code 1, never 2 - the deviation of the house 0/1/2 contract that REQ-002
pins (the script docstring names it)."""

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
