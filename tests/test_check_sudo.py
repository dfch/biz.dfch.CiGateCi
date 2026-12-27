# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""check-sudo on a good and a bad file (feat-1, task 110.140)."""

from _lib import EXIT_FAIL, EXIT_PASS

import check_sudo


def test_sudo_fails(tmp_path):
    bad = tmp_path / "bad.sh"
    bad.write_text("echo hi\nsudo rm -rf /\n", encoding="utf-8")
    assert check_sudo.main([str(bad)]) == EXIT_FAIL


def test_clean_passes(tmp_path):
    ok = tmp_path / "ok.sh"
    ok.write_text("echo hi\n# sudo is a word here\nrm -rf /\n", encoding="utf-8")
    assert check_sudo.main([str(ok)]) == EXIT_PASS
