# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""make-readme on good and bad fixture trees (feat-4-v1-1-0-betterleaks-gate-documentation,
REQ-004, task 120.150): the copies are byte-identical full copies of the en/de/fr README
TXT variants, a missing variant fails, and an ambiguous source (a second marker file) fails.
The build writes the READMEs, so every test builds its tree under the test tmp dir."""

import shutil
from pathlib import Path

import pytest

from _lib import EXIT_ERROR, EXIT_FAIL, EXIT_PASS, GateError

import make_readme

GOOD = Path(__file__).resolve().parent / "fixtures" / "readme" / "good"
EN_SOURCE = "docs/txt/en/aa/aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa-readme.md"
DE_SOURCE = "docs/txt/de/aa/aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa-readme.md"
FR_SOURCE = "docs/txt/fr/aa/aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa-readme.md"


def build_tree(tmp_path: Path) -> Path:
    """Copy the good fixture to the test tmp dir (the build writes the READMEs there)."""
    tree = tmp_path / "tree"
    shutil.copytree(GOOD, tree)
    return tree


def test_copies_are_byte_identical(tmp_path):
    tree = build_tree(tmp_path)
    assert make_readme.main(["--root", str(tree)]) == EXIT_PASS
    pairs = ((EN_SOURCE, "README.md"), (DE_SOURCE, "README.de.md"), (FR_SOURCE, "README.fr.md"))
    for source, target in pairs:
        assert (tree / target).read_bytes() == (tree / source).read_bytes()


def test_missing_variant_fails(tmp_path, capsys):
    tree = build_tree(tmp_path)
    (tree / DE_SOURCE).unlink()
    (tree / FR_SOURCE).unlink()
    assert make_readme.main(["--root", str(tree)]) == EXIT_FAIL
    out = capsys.readouterr().out
    assert "FAIL  de:" in out
    assert "FAIL  fr:" in out


def test_duplicate_marker_fails(tmp_path):
    tree = build_tree(tmp_path)
    extra = tree / "docs" / "txt" / "en" / "bb" / "bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb-readme.md"
    extra.parent.mkdir(parents=True)
    extra.write_text("<!-- readme-source: a second source is ambiguous -->\n", encoding="utf-8")
    assert make_readme.main(["--root", str(tree)]) == EXIT_FAIL


def test_bad_usage_is_an_error():
    assert make_readme.main(["--bogus"]) == EXIT_ERROR


def test_bad_root_is_an_error(tmp_path):
    with pytest.raises(GateError):
        make_readme.main(["--root", str(tmp_path / "missing")])
