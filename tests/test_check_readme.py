# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""check-readme on good and bad fixture trees (feat-4-v1-1-0-betterleaks-gate-documentation,
REQ-004, task 120.150): matching READMEs pass, a tampered or missing copy fails, and a
missing or ambiguous source TXT is an error (the gate cannot compare bytes against a source
it cannot read). The gate only reads, so the tests may run on the static fixture; the
tampered and missing cases build their tree under the test tmp dir."""

import shutil
from pathlib import Path

import pytest

from _lib import EXIT_ERROR, EXIT_FAIL, EXIT_PASS, GateError

import check_readme

GOOD = Path(__file__).resolve().parent / "fixtures" / "readme" / "good"


def build_tree(tmp_path: Path) -> Path:
    """Copy the good fixture to the test tmp dir (the tests tamper with their copy)."""
    tree = tmp_path / "tree"
    shutil.copytree(GOOD, tree)
    return tree


def test_matching_readmes_pass(capsys):
    assert check_readme.main(["--root", str(GOOD)]) == EXIT_PASS
    out = capsys.readouterr().out
    assert "all 3 READMEs byte-match" in out


def test_tampered_copy_fails(tmp_path, capsys):
    tree = build_tree(tmp_path)
    (tree / "README.md").write_bytes((tree / "README.md").read_bytes() + b"tampered\n")
    assert check_readme.main(["--root", str(tree)]) == EXIT_FAIL
    assert "FAIL  README.md:" in capsys.readouterr().out


def test_missing_copy_fails(tmp_path, capsys):
    tree = build_tree(tmp_path)
    (tree / "README.de.md").unlink()
    assert check_readme.main(["--root", str(tree)]) == EXIT_FAIL
    assert "the generated copy is missing" in capsys.readouterr().out


def test_missing_source_is_an_error(tmp_path):
    tree = build_tree(tmp_path)
    shutil.rmtree(tree / "docs")
    assert check_readme.main(["--root", str(tree)]) == EXIT_ERROR


def test_duplicate_source_is_an_error(tmp_path):
    tree = build_tree(tmp_path)
    extra = tree / "docs" / "txt" / "fr" / "bb" / "bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb-readme.md"
    extra.parent.mkdir(parents=True)
    extra.write_text("<!-- readme-source: a second source is ambiguous -->\n", encoding="utf-8")
    assert check_readme.main(["--root", str(tree)]) == EXIT_ERROR


def test_bad_usage_is_an_error():
    assert check_readme.main(["--bogus"]) == EXIT_ERROR


def test_bad_root_is_an_error(tmp_path):
    with pytest.raises(GateError):
        check_readme.main(["--root", str(tmp_path / "missing")])
