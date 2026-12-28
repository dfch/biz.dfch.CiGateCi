# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""The thin wrapper gates stop on a bad argument before they start an external tool
(feat-1, task 110.140). They run specmgr, zizmor, betterleaks and reuse, which the CI jobs
exercise; here only the argument handling is tested, offline."""

from _lib import EXIT_ERROR

import reuse_lint
import secret_scan
import validate


def test_validate_usage():
    assert validate.main(["--bogus"]) == EXIT_ERROR


def test_secret_scan_usage():
    assert secret_scan.main(["--bogus"]) == EXIT_ERROR


def test_reuse_lint_usage():
    assert reuse_lint.main(["--bogus"]) == EXIT_ERROR
