# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""check-translation-coverage on good and bad fixture trees (feat-4-v1-1-0-betterleaks-
gate-documentation, REQ-009, task 160.140; feat-6-gate-improvement-1-2-0, task 160.130):
a complete tree passes without findings, a missing mandated variant warns and fails
--strict, an orphan variant warns in any language (the de and an it fixture variant),
duplicate documents warn (the first one wins), and the operational failures - a missing
config, a malformed config line, invalid UTF-8 in the config, a config that mandates the
source language 'en', an empty tree - are errors (GateError, exit 2: the config contract,
the read_versions precedent). The gate is pure git enumeration: no uvx skip marker is
needed, the whole file runs offline, and the last test pins that no tool process ever
starts."""

from pathlib import Path

import pytest

from _lib import EXIT_ERROR, EXIT_FAIL, EXIT_PASS, GateError

import check_translation_coverage

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "check-translation-coverage"


def test_complete_tree_passes_without_findings(capsys):
    assert check_translation_coverage.main(["--root", str(FIXTURES / "complete")]) == EXIT_PASS
    out = capsys.readouterr().out
    assert "0 finding(s)" in out
    assert not [line for line in out.splitlines() if line.startswith("WARN")]


def test_complete_tree_passes_strict():
    assert check_translation_coverage.main(["--root", str(FIXTURES / "complete"), "--strict"]) == EXIT_PASS


def test_missing_mandated_variant_warns_and_passes(capsys):
    assert check_translation_coverage.main(["--root", str(FIXTURES / "missing")]) == EXIT_PASS
    out = capsys.readouterr().out
    assert "no de variant" in out
    assert "no fr variant" in out


def test_missing_mandated_variant_fails_strict():
    assert check_translation_coverage.main(["--root", str(FIXTURES / "missing"), "--strict"]) == EXIT_FAIL


def test_orphan_variant_warns_in_every_language(capsys):
    assert check_translation_coverage.main(["--root", str(FIXTURES / "orphan")]) == EXIT_PASS
    out = capsys.readouterr().out
    assert "orphan de variant" in out
    assert "orphan it variant" in out


def test_orphan_variant_fails_strict():
    assert check_translation_coverage.main(["--root", str(FIXTURES / "orphan"), "--strict"]) == EXIT_FAIL


def test_duplicate_documents_warn_and_pass(capsys):
    assert check_translation_coverage.main(["--root", str(FIXTURES / "duplicates")]) == EXIT_PASS
    out = capsys.readouterr().out
    assert "duplicate EN document" in out
    assert "0 finding(s)" not in out


def test_missing_config_is_an_error():
    with pytest.raises(GateError):
        check_translation_coverage.main(["--root", str(FIXTURES / "noconfig")])


def test_malformed_config_line_is_an_error():
    with pytest.raises(GateError):
        check_translation_coverage.main(["--root", str(FIXTURES / "malformed")])


def test_invalid_utf8_config_is_an_error(tmp_path):
    """Task 160.130: invalid UTF-8 in the config is an unreadable file (a
    UnicodeDecodeError, not an OSError) - a GateError, exit 2, the house config
    contract. The bad example is built at runtime (the seeded-bad-example precedent):
    invalid bytes are never a file of this repository. The bytes carry no SPDX tag -
    the gate fails at the decode step, before any line is parsed."""
    (tmp_path / "tools").mkdir()
    (tmp_path / "tools" / "translation-languages.txt").write_bytes(b"# de\n\xff\xfe\n")
    with pytest.raises(GateError, match="cannot read"):
        check_translation_coverage.main(["--root", str(tmp_path)])


def test_source_language_in_config_is_an_error():
    """Task 160.130: the source language 'en' cannot be a mandated variant language
    (a mandated EN variant is nonsensical) - a GateError, exit 2."""
    with pytest.raises(GateError, match="source language"):
        check_translation_coverage.main(["--root", str(FIXTURES / "source-language")])


def test_empty_tree_is_an_error():
    with pytest.raises(GateError):
        check_translation_coverage.main(["--root", str(FIXTURES / "empty")])


def test_bad_usage_is_an_error():
    assert check_translation_coverage.main(["--bogus"]) == EXIT_ERROR


def test_bad_root_is_an_error(tmp_path):
    with pytest.raises(GateError):
        check_translation_coverage.main(["--root", str(tmp_path / "missing")])


def test_the_gate_never_starts_a_tool():
    source = Path(check_translation_coverage.__file__).read_text(encoding="utf-8")
    assert "subprocess" not in source
    assert "uvx" not in source
