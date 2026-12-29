# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""check-pins on a good and bad fixture tree (feat-1, ACC-002, task 110.140)."""

from _lib import EXIT_FAIL, EXIT_PASS

import check_pins

HEX = "a" * 64
GOOD_VERSIONS = (
    "PYTHON_VERSION=3.14.11\n"
    "UV_VERSION=0.13.17\n"
    "JUST_VERSION=1.60.0\n"
    "PRE_COMMIT_VERSION=4.7.0\n"
    "SPECMGR_VERSION=0.40.0\n"
    "REUSE_VERSION=6.3.0\n"
    "ZIZMOR_VERSION=1.33.1\n"
    f"ACTIONLINT_IMAGE=rhysd/actionlint:1.7.12@sha256:{HEX}\n"
    f"BETTERLEAKS_IMAGE=ghcr.io/betterleaks/betterleaks:v2.0.3@sha256:{HEX}\n"
    # The supply-chain pins (feat-6-gate-improvement-1-2-0, phase 120).
    "CDXGEN_VERSION=12.9.3\n"
    "OSV_SCANNER_VERSION=2.8.1\n"
    f"OSV_SCANNER_SHA256={HEX}\n"
    # The java-pack SBOM plugin pin (feat-6, phase 120); decision D24 makes every key
    # of the full standard set required.
    "CYCLONEDX_MAVEN_PLUGIN_VERSION=2.9.3\n"
    # The dead-code pins (feat-6-gate-improvement-1-2-0, phase 130): the five tool pins
    # and the two checksums of the checksummed downloads (the OSV-Scanner pattern).
    "VULTURE_VERSION=2.16\n"
    "ROE_VERSION=1.5.2\n"
    "PMD_VERSION=7.31.0\n"
    f"PMD_SHA256={HEX}\n"
    "KNIP_VERSION=6.59.0\n"
    "LUACHECK_VERSION=1.2.0\n"
    f"LUACHECK_SHA256={HEX}\n"
    # The diagrams pin (feat-6-gate-improvement-1-2-0, phase 140): the PlantUML
    # renderer of the gate, a digest-pinned container.
    f"PLANTUML_IMAGE=plantuml/plantuml:1.2026.10@sha256:{HEX}\n"
    # The optional Tier 2 pins (feat-6-gate-improvement-1-2-0, phase 150; decision
    # D26): oasdiff (the checksummed download), coverage.py (the pinned uvx version)
    # and the two Maven plugins of the java coverage/mutation gates.
    "OASDIFF_VERSION=1.35.0\n"
    f"OASDIFF_SHA256={HEX}\n"
    "COVERAGE_VERSION=7.18.1\n"
    "JACOCO_VERSION=0.8.16\n"
    "PIT_VERSION=1.30.2\n"
)


def build(root, versions=GOOD_VERSIONS, python="3.14.11\n", precommit='minimum_pre_commit_version: "4.7.0"\n'):
    (root / "tools").mkdir(parents=True, exist_ok=True)
    (root / "tools" / "versions.env").write_text(versions, encoding="utf-8")
    (root / ".python-version").write_text(python, encoding="utf-8")
    (root / ".pre-commit-config.yaml").write_text(precommit, encoding="utf-8")
    return root


def test_pass(tmp_path):
    build(tmp_path)
    assert check_pins.main(["--root", str(tmp_path)]) == EXIT_PASS


def test_python_mismatch_fails(tmp_path):
    build(tmp_path, python="3.12.0\n")
    assert check_pins.main(["--root", str(tmp_path)]) == EXIT_FAIL


def test_missing_key_fails(tmp_path):
    build(tmp_path, versions=GOOD_VERSIONS.replace("ZIZMOR_VERSION=1.33.1\n", ""))
    assert check_pins.main(["--root", str(tmp_path)]) == EXIT_FAIL


def test_image_without_digest_fails(tmp_path):
    build(
        tmp_path,
        versions=GOOD_VERSIONS.replace(
            f"ACTIONLINT_IMAGE=rhysd/actionlint:1.7.12@sha256:{HEX}", "ACTIONLINT_IMAGE=rhysd/actionlint:1.7.12"
        ),
    )
    assert check_pins.main(["--root", str(tmp_path)]) == EXIT_FAIL


def test_missing_supply_chain_key_fails(tmp_path):
    # The vuln-scan pin of feat-6 (phase 120): the checksummed download of OSV-Scanner.
    build(tmp_path, versions=GOOD_VERSIONS.replace(f"OSV_SCANNER_SHA256={HEX}\n", ""))
    assert check_pins.main(["--root", str(tmp_path)]) == EXIT_FAIL


def test_missing_dead_code_key_fails(tmp_path):
    # The dead-code pins of feat-6 (phase 130): the five tool pins and the two
    # checksums of the checksummed downloads (the OSV-Scanner pattern).
    build(tmp_path, versions=GOOD_VERSIONS.replace("VULTURE_VERSION=2.16\n", ""))
    assert check_pins.main(["--root", str(tmp_path)]) == EXIT_FAIL


def test_missing_knip_key_fails(tmp_path):
    # KNIP_VERSION is one of the five dead-code pins of D24; phase 140 adds it to
    # REQUIRED_KEYS (it was the one pin the phase-130 list missed).
    build(tmp_path, versions=GOOD_VERSIONS.replace("KNIP_VERSION=6.59.0\n", ""))
    assert check_pins.main(["--root", str(tmp_path)]) == EXIT_FAIL


def test_missing_diagrams_key_fails(tmp_path):
    # The diagrams pin of feat-6 (phase 140): the PlantUML renderer of the gate, a
    # digest-pinned container.
    build(
        tmp_path,
        versions=GOOD_VERSIONS.replace("PLANTUML_IMAGE=plantuml/plantuml:1.2026.10@sha256:" + HEX + "\n", ""),
    )
    assert check_pins.main(["--root", str(tmp_path)]) == EXIT_FAIL


def test_missing_java_pack_sbom_key_fails(tmp_path):
    # The java-pack SBOM plugin pin (feat-6, phase 120; decision D24: required like
    # every other key of the full standard set).
    build(tmp_path, versions=GOOD_VERSIONS.replace("CYCLONEDX_MAVEN_PLUGIN_VERSION=2.9.3\n", ""))
    assert check_pins.main(["--root", str(tmp_path)]) == EXIT_FAIL


def test_missing_tier2_keys_fail(tmp_path):
    # The optional Tier 2 pins of feat-6 (phase 150; decision D26): oasdiff (the
    # checksummed download of the breaking-changes gate), coverage.py (the pinned uvx
    # version) and the two Maven plugins of the java coverage/mutation gates. Each key
    # missing stops the gate.
    for name, line in (
        ("oasdiff-version", "OASDIFF_VERSION=1.35.0\n"),
        ("oasdiff-sha256", f"OASDIFF_SHA256={HEX}\n"),
        ("coverage", "COVERAGE_VERSION=7.18.1\n"),
        ("jacoco", "JACOCO_VERSION=0.8.16\n"),
        ("pit", "PIT_VERSION=1.30.2\n"),
    ):
        root = tmp_path / name
        build(root, versions=GOOD_VERSIONS.replace(line, ""))
        assert check_pins.main(["--root", str(root)]) == EXIT_FAIL, name


def test_sha256_key_with_wrong_form_fails(tmp_path):
    build(tmp_path, versions=GOOD_VERSIONS.replace(f"OSV_SCANNER_SHA256={HEX}", "OSV_SCANNER_SHA256=not-a-sha256"))
    assert check_pins.main(["--root", str(tmp_path)]) == EXIT_FAIL
