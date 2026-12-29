# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""check-readme on good and bad fixture trees (feat-4-v1-1-0-betterleaks-gate-documentation,
REQ-004, task 120.150; feat-6-gate-improvement-1-2-0, task 160.120): matching READMEs
pass, a tampered or missing copy fails, and a missing or ambiguous source TXT is an error
(the gate cannot compare bytes against a source it cannot read) - and the report names the
offending file paths on ambiguity (task 160.120; the marker is the colon-terminated token
`readme-source:`, decision D27: prose that mentions the bare word is not a source). The
gate only reads, so the tests may run on the static fixture; the tampered and missing
cases build their tree under the test tmp dir."""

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


def test_duplicate_source_is_an_error(tmp_path, capsys):
    tree = build_tree(tmp_path)
    extra = tree / "docs" / "txt" / "fr" / "bb" / "bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb-readme.md"
    extra.parent.mkdir(parents=True)
    extra.write_text("<!-- readme-source: a second source is ambiguous -->\n", encoding="utf-8")
    assert check_readme.main(["--root", str(tree)]) == EXIT_ERROR
    # Task 160.120: the report names the offending file paths on ambiguity.
    out = capsys.readouterr().out
    assert "docs/txt/fr/aa/aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa-readme.md" in out
    assert "docs/txt/fr/bb/bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb-readme.md" in out


def test_bare_marker_word_is_not_a_source(tmp_path):
    """Task 160.120 (decision D27): prose that mentions the bare word `readme-source`
    (no colon) is not a source; the gate still resolves the one colon-terminated file."""
    tree = build_tree(tmp_path)
    prose = tree / "docs" / "txt" / "de" / "cc" / "cccccccc-cccc-cccc-cccc-cccccccccccc-readme.md"
    prose.parent.mkdir(parents=True)
    prose.write_text(
        "# Ein Rezeptdokument\n\nDieses Dokument beschreibt das readme-source-Marker;"
        " es nennt das nackte Wort und ist keine README-Quelle.\n",
        encoding="utf-8",
    )
    assert check_readme.main(["--root", str(tree)]) == EXIT_PASS


def test_bad_usage_is_an_error():
    assert check_readme.main(["--bogus"]) == EXIT_ERROR


def test_bad_root_is_an_error(tmp_path):
    with pytest.raises(GateError):
        check_readme.main(["--root", str(tmp_path / "missing")])
