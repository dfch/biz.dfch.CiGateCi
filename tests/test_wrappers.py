# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""The thin wrapper gates stop on a bad argument before they start an external tool
(feat-1, task 110.140; the supply-chain gates of feat-6, phase 120; the gate expansion of
feat-6, phase 140). They run specmgr, zizmor, betterleaks and reuse, which the CI jobs
exercise; here only the argument handling is tested, offline. The vuln-scan gate fails
closed and exits 1 even on a usage error - the deviation of the house contract that
REQ-002 pins."""

import pytest

from _lib import EXIT_ERROR, EXIT_FAIL

import build_dotnet
import build_java
import build_js_ts
import check_branch_flow
import dead_code
import diagrams
import format_dotnet
import format_java
import format_js_ts
import license_check
import reuse_lint
import secret_scan
import sbom
import test_dotnet
import test_java
import test_js_ts
import validate
import vuln_scan

# The per-pack build, format and test gates of feat-6, phase 140 (task 140.120).
PACK_GATES = [
    format_dotnet,
    build_dotnet,
    test_dotnet,
    format_java,
    build_java,
    test_java,
    format_js_ts,
    build_js_ts,
    test_js_ts,
]


def test_validate_usage():
    assert validate.main(["--bogus"]) == EXIT_ERROR


def test_secret_scan_usage():
    assert secret_scan.main(["--bogus"]) == EXIT_ERROR


def test_reuse_lint_usage():
    assert reuse_lint.main(["--bogus"]) == EXIT_ERROR


def test_sbom_usage():
    assert sbom.main(["--bogus"]) == EXIT_ERROR


def test_dead_code_usage():
    assert dead_code.main(["--bogus"]) == EXIT_ERROR


def test_diagrams_usage():
    assert diagrams.main(["--bogus"]) == EXIT_ERROR


def test_check_branch_flow_usage():
    assert check_branch_flow.main(["--bogus"]) == EXIT_ERROR


@pytest.mark.parametrize("module", PACK_GATES)
def test_pack_gate_usage(module):
    assert module.main(["--bogus"]) == EXIT_ERROR


def test_license_check_usage():
    assert license_check.main(["--bogus"]) == EXIT_ERROR


def test_vuln_scan_usage_fails_closed():
    # Fail closed: the gate exits 1, never 2 (REQ-002, the script docstring).
    assert vuln_scan.main(["--bogus"]) == EXIT_FAIL
