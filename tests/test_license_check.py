# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""license-check on the fixture trees (feat-6-gate-improvement-1-2-0, task 120.120;
ACC-002): the SBOM licences against the permitted-licences list, the table of names,
and the NOTICE and license-attribution check folded in (the SpecMgr model).

The tests run offline: the SBOMs, the lists and the NOTICE files are the fixtures of
tests/fixtures/license-check/; the SPDX expressions are parsed with the locked
license-expression library (the dev group of pyproject.toml). The exit contract is the
house one: 0 pass, 1 a licence not permitted or not known or a NOTICE gap, 2 an
operational error."""

from pathlib import Path

import pytest

from _lib import EXIT_ERROR, EXIT_FAIL, EXIT_PASS, GateError

import license_check

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "license-check"


def test_good_sbom_passes(capsys):
    root = FIXTURES / "good"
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


def test_not_permitted_licence_fails(capsys):
    assert license_check.main(["--root", str(FIXTURES / "bad-permitted")]) == EXIT_FAIL
    assert "GPL-3.0-only" in capsys.readouterr().out


def test_unknown_licences_fail(capsys):
    assert license_check.main(["--root", str(FIXTURES / "bad-unknown")]) == EXIT_FAIL
    output = capsys.readouterr().out
    assert "not in the table of names" in output  # the free name
    assert "has no licence in the SBOM" in output  # the component without a licence
    assert "LicenseRef" in output  # the LicenseRef entry


def test_notice_listing_every_dependency_passes():
    assert license_check.main(["--root", str(FIXTURES / "notice-ok")]) == EXIT_PASS


def test_notice_gap_fails(capsys):
    assert license_check.main(["--root", str(FIXTURES / "notice-gap")]) == EXIT_FAIL
    output = capsys.readouterr().out
    # beta is a direct runtime dependency the NOTICE does not list; gamma is optional,
    # so the NOTICE check does not ask for it (one gap only).
    assert "beta@1.0.0" in output
    assert "NOTICE gaps: 1" in output


def test_no_sbom_is_an_operational_error():
    with pytest.raises(GateError):
        license_check.main(["--root", str(FIXTURES / "no-sbom")])


def test_bad_root_is_an_operational_error(tmp_path):
    with pytest.raises(GateError):
        license_check.main(["--root", str(tmp_path / "missing")])


def test_usage():
    assert license_check.main(["--bogus"]) == EXIT_ERROR


def test_normalize_name():
    assert license_check.normalize_name("PyYAML") == "pyyaml"
    assert license_check.normalize_name("python-dotenv") == license_check.normalize_name("python_dotenv")
    assert license_check.normalize_name("boolean.py") == license_check.normalize_name("boolean-py")
