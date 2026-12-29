# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""sbom: the pack detection, the empty SBOM of a repository without manifests and the
cdxgen run of the python pack (feat-6-gate-improvement-1-2-0, task 120.100).

The detection and the empty SBOM run offline on the fixture trees of
tests/fixtures/sbom/. The cdxgen run needs the npm package of the pin: the test skips
when npm is not installed, and when the npm registry cannot be reached (the builder
installs cdxgen into the build/tools/ of the --root scratch tree - the repo-level cache
does not serve the --root seam, decision D31, review fix C3), so the offline suite stays
intact (the Docker pattern of test_secret_scan.py)."""

import json
import shutil
import socket
from pathlib import Path

import pytest

from _lib import EXIT_ERROR, EXIT_PASS, GateError

import sbom

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "sbom"


def npm_registry_reachable() -> bool:
    """True when the npm registry answers (the install of the cdxgen package needs it)."""
    try:
        with socket.create_connection(("registry.npmjs.org", 443), timeout=3):
            return True
    except OSError:
        return False


# The C3 rule (review fix): a marker reflects what the gate ACTUALLY installs or requires.
# The sbom builder installs cdxgen into the build/tools/ of the --root scratch tree, never
# into the repository's build/tools/ - the repo-level cache does not serve the --root seam,
# so the marker asks only for npm and the registry (the install needs both).
requires_npm = pytest.mark.skipif(
    shutil.which("npm") is None or not npm_registry_reachable(),
    reason="npm or the npm registry is not available (the builder installs the cdxgen package into the scratch root)",
)


def test_detect_packs_per_pack():
    assert sbom.detect_packs(FIXTURES / "python-only") == ["python"]
    assert sbom.detect_packs(FIXTURES / "js-ts-only") == ["js-ts"]
    assert sbom.detect_packs(FIXTURES / "java-only") == ["java"]
    assert sbom.detect_packs(FIXTURES / "no-manifests") == []
    assert sbom.detect_packs(FIXTURES / "all-three") == ["python", "js-ts", "java"]


def test_no_manifests_writes_an_empty_sbom(tmp_path):
    root = tmp_path / "root"
    shutil.copytree(FIXTURES / "no-manifests", root)
    assert sbom.main(["--root", str(root)]) == EXIT_PASS
    out = root / "build" / "sbom" / "project.cdx.json"
    data = json.loads(out.read_text(encoding="utf-8"))
    assert data["bomFormat"] == "CycloneDX"
    assert data["components"] == []


def test_old_sbom_files_are_removed(tmp_path):
    root = tmp_path / "root"
    shutil.copytree(FIXTURES / "no-manifests", root)
    old = root / "build" / "sbom" / "old.cdx.json"
    old.parent.mkdir(parents=True)
    old.write_text("{}", encoding="utf-8")
    assert sbom.main(["--root", str(root)]) == EXIT_PASS
    assert not old.exists()
    assert (root / "build" / "sbom" / "project.cdx.json").is_file()


def test_java_pack_without_the_wrapper_is_an_operational_error(tmp_path):
    root = tmp_path / "root"
    shutil.copytree(FIXTURES / "java-only", root)
    (root / "tools").mkdir()
    (root / "tools" / "versions.env").write_text("CYCLONEDX_MAVEN_PLUGIN_VERSION=2.9.3\n", encoding="utf-8")
    with pytest.raises(GateError):
        sbom.main(["--root", str(root)])


def test_java_pack_without_the_plugin_pin_is_an_operational_error(tmp_path):
    root = tmp_path / "root"
    shutil.copytree(FIXTURES / "java-only", root)
    wrapper = root / "mvnw"
    wrapper.write_text("#!/usr/bin/env bash\nexit 0\n", encoding="utf-8")
    wrapper.chmod(0o755)
    (root / "tools").mkdir()
    (root / "tools" / "versions.env").write_text("PYTHON_VERSION=3.14.11\n", encoding="utf-8")
    with pytest.raises(GateError):
        sbom.main(["--root", str(root)])


def test_usage():
    assert sbom.main(["--bogus"]) == EXIT_ERROR


@requires_npm
def test_python_pack_makes_an_sbom_with_cdxgen(tmp_path):
    # The fixture has no dependency: cdxgen makes a valid SBOM with no component, and
    # the run needs no network.
    root = tmp_path / "root"
    shutil.copytree(FIXTURES / "python-only", root)
    assert sbom.main(["--root", str(root)]) == EXIT_PASS
    out = root / "build" / "sbom" / "python.cdx.json"
    data = json.loads(out.read_text(encoding="utf-8"))
    assert data["bomFormat"] == "CycloneDX"
    assert data["components"] == []
