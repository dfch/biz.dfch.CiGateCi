# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""license-check on the fixture trees (feat-6-gate-improvement-1-2-0, task 120.120;
ACC-002): the SBOM licences against the permitted-licences list, the table of names,
and the NOTICE and license-attribution check folded in (the SpecMgr model).

The tests run offline: the SBOMs, the lists and the NOTICE files are the fixtures of
tests/fixtures/license-check/; the SPDX expressions are parsed with the locked
license-expression library (the dev group of pyproject.toml). The SBOM fixtures are
COMMITTED files (sbom-fixture.cdx.json in the tree): the build/sbom/ layout the gate
reads is the generated output of the sbom recipe (gitignored - the unanchored build/
rule), so every test materializes the fixture into the build/sbom/ of a scratch copy
of the tree (the CI hermeticity fix, issue #6: the tests never depend on untracked
files; a fresh checkout runs the suite exactly as this one). The exit contract is the
house one: 0 pass, 1 a licence not permitted or not known or a NOTICE gap, 2 an
operational error."""

import shutil
from pathlib import Path

import pytest

from _lib import EXIT_ERROR, EXIT_FAIL, EXIT_PASS, GateError

import license_check

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "license-check"


def prepare_tree(tmp_path: Path, name: str) -> Path:
    """A scratch copy of a fixture tree with its SBOM fixture materialized into build/sbom/.

    The committed SBOM fixture (sbom-fixture.cdx.json in the tree) moves into the
    generated build/sbom/ layout the gate reads; a tree without the fixture (no-sbom)
    stays without an SBOM and the gate raises GateError (the designed no-SBOM path).
    """
    root = tmp_path / name
    shutil.copytree(FIXTURES / name, root)
    fixture = root / "sbom-fixture.cdx.json"
    if fixture.exists():
        target = root / "build" / "sbom"
        target.mkdir(parents=True)
        shutil.move(fixture, target / "sbom.cdx.json")
    return root


def test_good_sbom_passes(capsys, tmp_path):
    root = prepare_tree(tmp_path, "good")
    assert license_check.main(["--root", str(root)]) == EXIT_PASS
    output = capsys.readouterr().out
    # The free name of bsd-pkg gets its identity from the table of names.
    assert "name 'BSD License' is BSD-3-Clause" in output
    # The OR expression passes when one alternative is permitted.
    assert "Apache-2.0 OR MIT" in output
    # The nested component is checked too.
    assert "child-pkg@4.1.0" in output
    # No NOTICE file: the NOTICE check is skipped.
    assert "NOTICE check is skipped" in output


def test_not_permitted_licence_fails(capsys, tmp_path):
    assert license_check.main(["--root", str(prepare_tree(tmp_path, "bad-permitted"))]) == EXIT_FAIL
    assert "GPL-3.0-only" in capsys.readouterr().out


def test_unknown_licences_fail(capsys, tmp_path):
    assert license_check.main(["--root", str(prepare_tree(tmp_path, "bad-unknown"))]) == EXIT_FAIL
    output = capsys.readouterr().out
    assert "not in the table of names" in output  # the free name
    assert "has no licence in the SBOM" in output  # the component without a licence
    assert "LicenseRef" in output  # the LicenseRef entry


def test_notice_listing_every_dependency_passes(tmp_path):
    assert license_check.main(["--root", str(prepare_tree(tmp_path, "notice-ok"))]) == EXIT_PASS


def test_notice_gap_fails(capsys, tmp_path):
    assert license_check.main(["--root", str(prepare_tree(tmp_path, "notice-gap"))]) == EXIT_FAIL
    output = capsys.readouterr().out
    # beta is a direct runtime dependency the NOTICE does not list; gamma is optional,
    # so the NOTICE check does not ask for it (one gap only).
    assert "beta@1.0.0" in output
    assert "NOTICE gaps: 1" in output


def test_no_sbom_is_an_operational_error(tmp_path):
    # The no-sbom tree carries no SBOM fixture: prepare_tree copies it as it is and the
    # gate raises GateError (the designed no-SBOM path).
    with pytest.raises(GateError):
        license_check.main(["--root", str(prepare_tree(tmp_path, "no-sbom"))])


def test_bad_root_is_an_operational_error(tmp_path):
    with pytest.raises(GateError):
        license_check.main(["--root", str(tmp_path / "missing")])


def test_usage():
    assert license_check.main(["--bogus"]) == EXIT_ERROR


def test_normalize_name():
    assert license_check.normalize_name("PyYAML") == "pyyaml"
    assert license_check.normalize_name("python-dotenv") == license_check.normalize_name("python_dotenv")
    assert license_check.normalize_name("boolean.py") == license_check.normalize_name("boolean-py")


# --- the unreadable config inputs (the A1 fix, decision D31) -------------------------------
#
# Invalid UTF-8 in a config input is an unreadable file like a missing one: GateError
# (exit 2), never a traceback that escapes main_wrapper (the phase-160 pattern of
# tools/translation-languages.txt). The bad inputs are built at runtime under the test tmp
# dir (the D27(f) precedent: invalid bytes are never a file of this repository).


def test_invalid_utf8_permitted_list_is_an_error(tmp_path):
    root = prepare_tree(tmp_path, "good")
    (root / "tools" / "license" / "permitted-licenses.txt").write_bytes(b"MIT\nApache-2.0\n\xff\xfe\n")
    with pytest.raises(GateError, match="cannot read"):
        license_check.main(["--root", str(root)])


def test_invalid_utf8_names_table_is_an_error(tmp_path):
    root = prepare_tree(tmp_path, "good")
    (root / "tools" / "license" / "license-names.txt").write_bytes(b"BSD License => BSD-3-Clause\n\x80\x81\n")
    with pytest.raises(GateError, match="cannot read"):
        license_check.main(["--root", str(root)])


def test_invalid_utf8_notice_is_an_error(tmp_path):
    root = prepare_tree(tmp_path, "notice-ok")
    (root / "NOTICE").write_bytes(b"alpha\nCopyright (c) 2026.\n\xff\xfe\n")
    with pytest.raises(GateError, match="cannot read"):
        license_check.main(["--root", str(root)])


def test_invalid_utf8_sbom_is_an_error(tmp_path):
    root = prepare_tree(tmp_path, "good")
    (root / "build" / "sbom" / "sbom.cdx.json").write_bytes(b'{"bomFormat": "CycloneDX"\n\x80\n')
    with pytest.raises(GateError, match="cannot read"):
        license_check.main(["--root", str(root)])


# --- the structured NOTICE check (the G2 fix, decision D31) ---------------------------------


def test_notice_prose_mention_does_not_satisfy_the_check(tmp_path):
    # G2: a dependency name in unrelated prose must not satisfy the attribution - only an
    # entry line (the name at the start of a line, a list marker may lead it) lists it.
    root = prepare_tree(tmp_path, "notice-ok")
    (root / "NOTICE").write_text(
        "fixture-project\n\nTHIRD-PARTY NOTICES\n-------------------\n\nalpha\n"
        "Copyright (c) 2026 the alpha authors. License: MIT.\n\n"
        "The beta project is unrelated prose about this product.\n",
        encoding="utf-8",
    )
    assert license_check.main(["--root", str(root)]) == EXIT_FAIL


def test_notice_entry_names_are_the_listed_ones():
    # The unit of the structured check: entry lines (a bare name, a `- ` or `1. ` marker)
    # list the name; a prose sentence does not.
    names = license_check.notice_tokens("This product includes alpha and beta.\n- python-dotenv\n1. PyYAML\n")
    assert license_check.normalize_name("python-dotenv") in names
    assert license_check.normalize_name("PyYAML") in names
    assert license_check.normalize_name("alpha") not in names
    assert license_check.normalize_name("beta") not in names
