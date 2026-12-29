# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""The thin wrapper gates stop on a bad argument before they start an external tool
(feat-1, task 110.140; the supply-chain gates of feat-6, phase 120). They run specmgr,
zizmor, betterleaks and reuse, which the CI jobs exercise; here only the argument
handling is tested, offline. The vuln-scan gate fails closed and exits 1 even on a
usage error - the deviation of the house contract that REQ-002 pins."""

from _lib import EXIT_ERROR, EXIT_FAIL

import dead_code
import license_check
import reuse_lint
import secret_scan
import sbom
import validate
import vuln_scan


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


def test_license_check_usage():
    assert license_check.main(["--bogus"]) == EXIT_ERROR


def test_vuln_scan_usage_fails_closed():
    # Fail closed: the gate exits 1, never 2 (REQ-002, the script docstring).
    assert vuln_scan.main(["--bogus"]) == EXIT_FAIL
