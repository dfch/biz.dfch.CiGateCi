# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""make-readme on good and bad fixture trees (feat-4-v1-1-0-betterleaks-gate-documentation,
REQ-004, task 120.150; feat-6-gate-improvement-1-2-0, tasks 160.100/160.120): the copies
are byte-identical full copies of the en/de/fr README TXT variants, a missing variant
fails, and an ambiguous source (a second marker file) fails - and the build is ATOMIC
(task 160.100): a bad source exits without partial copies, and the report names the
offending file paths on ambiguity (task 160.120). The marker is the colon-terminated
token `readme-source:` (decision D27): prose that mentions the bare word is not a
source. The build writes the READMEs, so every test builds its tree under the test tmp
dir."""

import shutil
from pathlib import Path

import pytest

from _lib import EXIT_ERROR, EXIT_FAIL, EXIT_PASS, GateError

import make_readme

GOOD = Path(__file__).resolve().parent / "fixtures" / "readme" / "good"
EN_SOURCE = "docs/txt/en/aa/aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa-readme.md"
DE_SOURCE = "docs/txt/de/aa/aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa-readme.md"
FR_SOURCE = "docs/txt/fr/aa/aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa-readme.md"
TARGETS = ("README.md", "README.de.md", "README.fr.md")


def build_tree(tmp_path: Path) -> Path:
    """Copy the good fixture to the test tmp dir (the build writes the READMEs there)."""
    tree = tmp_path / "tree"
    shutil.copytree(GOOD, tree)
    return tree


def remove_copies(tree: Path) -> None:
    """Delete the three generated copies (the atomicity tests assert they stay absent)."""
    for target in TARGETS:
        (tree / target).unlink()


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


def test_missing_variant_writes_no_partial_copy(tmp_path, capsys):
    """Task 160.100 (the atomic build): the valid en/fr sources are NOT copied when the
    de source is missing - no partial build (ACC-011)."""
    tree = build_tree(tmp_path)
    remove_copies(tree)
    (tree / DE_SOURCE).unlink()
    assert make_readme.main(["--root", str(tree)]) == EXIT_FAIL
    out = capsys.readouterr().out
    assert "FAIL  de:" in out
    assert "the READMEs were not built" in out
    for target in TARGETS:
        assert not (tree / target).exists(), f"{target} was copied despite the invalid build"


def test_ambiguous_source_writes_no_partial_copy(tmp_path, capsys):
    """Task 160.100: an ambiguous source (a second en marker) also exits without copies."""
    tree = build_tree(tmp_path)
    remove_copies(tree)
    extra = tree / "docs" / "txt" / "en" / "bb" / "bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb-readme.md"
    extra.parent.mkdir(parents=True)
    extra.write_text("<!-- readme-source: a second source is ambiguous -->\n", encoding="utf-8")
    assert make_readme.main(["--root", str(tree)]) == EXIT_FAIL
    out = capsys.readouterr().out
    assert "FAIL  en:" in out
    for target in TARGETS:
        assert not (tree / target).exists(), f"{target} was copied despite the invalid build"


def test_ambiguous_source_names_the_offending_paths(tmp_path, capsys):
    """Task 160.120: the report names the offending file paths on ambiguity."""
    tree = build_tree(tmp_path)
    extra = tree / "docs" / "txt" / "en" / "bb" / "bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb-readme.md"
    extra.parent.mkdir(parents=True)
    extra.write_text("<!-- readme-source: a second source is ambiguous -->\n", encoding="utf-8")
    assert make_readme.main(["--root", str(tree)]) == EXIT_FAIL
    out = capsys.readouterr().out
    assert EN_SOURCE in out
    assert "docs/txt/en/bb/bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb-readme.md" in out


def test_bare_marker_word_is_not_a_source(tmp_path):
    """Task 160.120 (decision D27): the marker is the colon-terminated token
    `readme-source:`; prose that mentions the bare word is not a source, so the build
    still resolves exactly one source per language."""
    tree = build_tree(tmp_path)
    prose = tree / "docs" / "txt" / "en" / "cc" / "cccccccc-cccc-cccc-cccc-cccccccccccc-readme.md"
    prose.parent.mkdir(parents=True)
    prose.write_text(
        "# A recipe document\n\nThis file documents the readme-source marker convention;\n"
        "it mentions the bare word and is not a README source.\n",
        encoding="utf-8",
    )
    assert make_readme.main(["--root", str(tree)]) == EXIT_PASS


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
