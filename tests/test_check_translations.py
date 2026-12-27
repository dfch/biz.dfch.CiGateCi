# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""check-translations on good and bad fixture trees (feat-4-v1-1-0-betterleaks-gate-
documentation, REQ-006, task 120.150): a clean tree passes without findings, a stale
variant warns and fails --strict, missing variants warn and pass (and fail --strict), and
the --root seam points the enumeration and the drift tool (SPECMGR_DOCS_DIR) at the fixture
tree.

The drift check runs the pinned specmgr via uvx (the archive is cached locally and
downloadable in CI), so the tree tests carry a uvx skip marker and the offline suite stays
intact; the usage and root tests need no tool and always run."""

import shutil
from pathlib import Path

import pytest

from _lib import EXIT_ERROR, EXIT_FAIL, EXIT_PASS, GateError

import check_translations

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "check-translations"


def uvx_available() -> bool:
    """True when uvx is installed (the drift check runs the pinned specmgr with it)."""
    return shutil.which("uvx") is not None


requires_uvx = pytest.mark.skipif(
    not uvx_available(), reason="uvx is not installed (the gate runs the pinned specmgr via uvx)"
)


@requires_uvx
def test_clean_tree_passes_without_findings(capsys):
    assert check_translations.main(["--root", str(FIXTURES / "clean")]) == EXIT_PASS
    out = capsys.readouterr().out
    assert "0 finding(s)" in out
    assert not [line for line in out.splitlines() if line.startswith("WARN")]


@requires_uvx
def test_clean_tree_passes_strict():
    assert check_translations.main(["--root", str(FIXTURES / "clean"), "--strict"]) == EXIT_PASS


@requires_uvx
def test_missing_variants_warn_and_pass(capsys):
    assert check_translations.main(["--root", str(FIXTURES / "missing")]) == EXIT_PASS
    out = capsys.readouterr().out
    assert "no de variant" in out
    assert "no fr variant" in out


@requires_uvx
def test_missing_variants_fail_strict():
    assert check_translations.main(["--root", str(FIXTURES / "missing"), "--strict"]) == EXIT_FAIL


@requires_uvx
def test_stale_variant_warns_and_passes(capsys):
    assert check_translations.main(["--root", str(FIXTURES / "stale")]) == EXIT_PASS
    assert "stale" in capsys.readouterr().out


@requires_uvx
def test_stale_variant_fails_strict(capsys):
    assert check_translations.main(["--root", str(FIXTURES / "stale"), "--strict"]) == EXIT_FAIL
    assert "stale" in capsys.readouterr().out


def test_bad_usage_is_an_error():
    assert check_translations.main(["--bogus"]) == EXIT_ERROR


def test_bad_root_is_an_error(tmp_path):
    with pytest.raises(GateError):
        check_translations.main(["--root", str(tmp_path / "missing")])
