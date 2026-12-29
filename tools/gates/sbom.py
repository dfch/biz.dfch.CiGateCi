# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""Builder sbom: the CycloneDX SBOM files of this repository into build/sbom/
(feat-6-gate-improvement-1-2-0, task 120.100; REQ-002).

One SBOM per language pack the repository carries; the detection reads the manifests
at the root (the SpecMgrDemo model, tools/gates/sbom.sh):

  * python (pyproject.toml or uv.lock): cdxgen --type python;
  * js-ts (package.json): cdxgen --type js;
  * java (pom.xml): the Maven Wrapper with the cyclonedx-maven-plugin goal
    makeAggregateBom (the version is CYCLONEDX_MAVEN_PLUGIN_VERSION of
    tools/versions.env; the wrapper pins Maven, and the script never uses the Maven of
    the machine - the SpecMgrDemo rule G1).

cdxgen is the npm package @cyclonedx/cdxgen (the pinning rule: a pinned npm package
version, CDXGEN_VERSION of tools/versions.env). The script installs it into
build/tools/cdxgen with npm when the installed version is not the pin, and it runs it
with the license-compliance profile (the licence metadata comes from the registries;
the first run needs the network). The java plugin is resolved by Maven from the local
repository with the pinned version.

A repository without a manifest gets one valid SBOM with `components: []`
(project.cdx.json, the SpecMgrDemo convention): there is nothing to scan, and the
vuln-scan gate stops for an empty SBOM (OSV-Scanner exit code 128, fail closed).

The output convention is the SpecMgrDemo one: build/sbom/*.cdx.json (build/ is in
.gitignore). The script deletes the old *.cdx.json files first, so no old file can
pass for the new one.

This is a builder, not a gate: the vuln-scan and license-check gates read the files
(sbom is their prerequisite in the justfile; it has no CI job of its own). The exit
codes are the house contract: 0 pass, 2 an operational error (a manifest without its
tool or its pin, a failed run).

Usage: uv run --frozen python tools/gates/sbom.py [--root DIR]
  --root: the repository to make the SBOMs for (default: this repository; the tests
    use fixture trees).
"""

import json
import os
import shutil
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from _lib import (
    EXIT_ERROR,
    EXIT_PASS,
    REPO_ROOT,
    VERSIONS_FILE,
    GateError,
    main_wrapper,
    read_versions,
    run,
    version,
)

SBOM_DIR = Path("build") / "sbom"
TOOL_DIR = Path("build") / "tools" / "cdxgen"
# The cdxgen arguments of the SpecMgrDemo model (sbom.sh): the licence metadata with
# the license-compliance profile, the SBOM validated by the tool itself. The builder
# adds --no-install-deps: cdxgen must not install anything (its auto-install creates a
# virtual environment of its own and instruments the project into the SBOM, which makes
# the SBOM depend on the machine); the SBOM reflects the manifests and the lock file.
CDXGEN_ARGS = (
    "--spec-version",
    "1.6",
    "--profile",
    "license-compliance",
    "--fail-on-error",
    "--no-install-deps",
)
# The environment variables that name the active Python environment. cdxgen resolves a
# Python project without a lock file by installing it into the active environment and
# listing its packages; the SBOM must reflect the manifests and the lock file, not the
# machine, so the builder takes these away from the cdxgen run.
VENV_ENV_KEYS = ("VIRTUAL_ENV", "UV_PROJECT_ENVIRONMENT")
# The sidecar file of the cdxgen static-analysis fallback (atom parsedeps): it writes
# deps.slices.json into the folder it runs in; the builder deletes it after the run, so
# the repository stays clean.
SLICES_FILE = "deps.slices.json"
# The cyclonedx-maven-plugin goal of the SpecMgrDemo model (sbom.sh).
MAVEN_GOAL = "org.cyclonedx:cyclonedx-maven-plugin:{version}:makeAggregateBom"
MAVEN_ARGS = ("--batch-mode", "--file", "pom.xml", "-DoutputFormat=json", "-DoutputName=bom", "-DschemaVersion=1.6")


def detect_packs(root: Path) -> list[str]:
    """Return the packs the manifests at the root name, in the build order."""
    packs = []
    if (root / "pyproject.toml").is_file() or (root / "uv.lock").is_file():
        packs.append("python")
    if (root / "package.json").is_file():
        packs.append("js-ts")
    if (root / "pom.xml").is_file():
        packs.append("java")
    return packs


def cdxgen_bin(root: Path, cdxgen_version: str) -> Path:
    """Return the cdxgen binary of the pin, installing it into build/tools/cdxgen when needed.

    The installed version is read from node_modules/@cyclonedx/cdxgen/package.json (the
    SpecMgrDemo model); a binary of another version is replaced by a new install. The
    install is `npm install --prefix build/tools/cdxgen @cyclonedx/cdxgen@<pin>`: the
    version is exact (the pinning rule: a pinned npm package version).
    """
    tool_dir = root / TOOL_DIR
    package = tool_dir / "node_modules" / "@cyclonedx" / "cdxgen" / "package.json"
    binary = tool_dir / "node_modules" / ".bin" / "cdxgen"
    if binary.is_file() and package.is_file():
        try:
            installed = json.loads(package.read_text(encoding="utf-8")).get("version")
        except (OSError, ValueError) as error:
            raise GateError(f"cannot read the version of the installed cdxgen ({package}): {error}") from error
        if installed == cdxgen_version:
            return binary
        print(f"sbom: the installed cdxgen is {installed}, but the pin is {cdxgen_version}; it is replaced.")
    npm = shutil.which("npm")
    if npm is None:
        raise GateError(
            "npm is not installed (the SBOM builder installs the cdxgen package with it; "
            "the node of the machine or of the runner provides npm)"
        )
    code = run(
        [
            npm,
            "install",
            "--prefix",
            str(tool_dir),
            f"@cyclonedx/cdxgen@{cdxgen_version}",
            "--no-audit",
            "--no-fund",
            "--loglevel=error",
            # The install does not need lifecycle scripts (cdxgen carries none, verified
            # 2026-12-29; decision D31, review fix G4): --ignore-scripts keeps the install
            # supply-chain-safe, like the frozen install of the js-ts pack.
            "--ignore-scripts",
        ],
        cwd=root,
    )
    if code != 0:
        raise GateError(f"`npm install` ended with exit code {code}; cdxgen {cdxgen_version} did not install")
    if not binary.is_file():
        raise GateError(f"{binary} does not exist after the install; cdxgen did not start")
    return binary


def make_cdxgen_sbom(root: Path, out: Path, pack_type: str) -> None:
    """Make one SBOM with cdxgen (the python and the js-ts packs)."""
    cdxgen_version = version(read_versions(root / VERSIONS_FILE), "CDXGEN_VERSION")
    binary = cdxgen_bin(root, cdxgen_version)
    print(f"sbom: cdxgen {cdxgen_version} (--type {pack_type}) makes {out.relative_to(root)}")
    code = run(
        [str(binary), "--type", pack_type, *CDXGEN_ARGS, "--output", str(out), str(root)],
        cwd=root,
        unset=VENV_ENV_KEYS,
    )
    if code != 0:
        raise GateError(f"cdxgen ended with exit code {code}; the SBOM of the {pack_type} pack was not made")
    if not out.is_file():
        raise GateError(f"cdxgen did not make {out}")
    slices = root / SLICES_FILE
    if slices.is_file():
        slices.unlink()  # the sidecar of the static-analysis fallback; the repository stays clean


def make_java_sbom(root: Path, out: Path) -> None:
    """Make the SBOM of the java pack with the Maven Wrapper and the cyclonedx-maven-plugin."""
    plugin_version = version(read_versions(root / VERSIONS_FILE), "CYCLONEDX_MAVEN_PLUGIN_VERSION")
    wrapper = root / "mvnw"
    if not wrapper.is_file() or not os.access(wrapper, os.X_OK):
        raise GateError(
            "pom.xml exists, but mvnw does not (or is not executable). The script must not use the Maven of the "
            "machine or of the runner; add the Maven Wrapper (packs/java/README.md)."
        )
    target = root / "target" / "bom.json"
    if target.is_file():
        target.unlink()  # no old file can pass for the new one
    print(f"sbom: mvnw with cyclonedx-maven-plugin {plugin_version} makes {out.relative_to(root)}")
    code = run([str(wrapper), *MAVEN_ARGS, MAVEN_GOAL.format(version=plugin_version)], cwd=root)
    if code != 0:
        raise GateError(f"mvnw ended with exit code {code}; the SBOM of the java pack was not made")
    if not target.is_file():
        raise GateError(f"mvnw did not make {target}")
    shutil.copyfile(target, out)


def write_empty_sbom(out: Path) -> None:
    """Write a valid SBOM with no component (the SpecMgrDemo convention for a repository without manifests)."""
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    sbom = {
        "bomFormat": "CycloneDX",
        "specVersion": "1.6",
        "serialNumber": f"urn:uuid:{uuid4()}",
        "version": 1,
        "metadata": {"timestamp": now, "component": {"type": "application", "name": out.parent.parent.parent.name}},
        "components": [],
    }
    out.write_text(json.dumps(sbom, indent=2) + "\n", encoding="utf-8")


def main(argv: list[str]) -> int:
    root = REPO_ROOT
    if argv[:1] == ["--root"] and len(argv) == 2:
        root = Path(argv[1]).resolve()
        if not root.is_dir():
            raise GateError(f"{root} is not a directory")
    elif argv:
        print("usage: sbom.py [--root DIR]")
        return EXIT_ERROR

    packs = detect_packs(root)
    out_dir = root / SBOM_DIR
    out_dir.mkdir(parents=True, exist_ok=True)
    for old in sorted(out_dir.glob("*.cdx.json")):
        old.unlink()  # no old file can pass for the new one

    if not packs:
        print(f"sbom: no pyproject.toml, no package.json and no pom.xml at the root of {root}")
        print("sbom: nothing to scan; the SBOM has no component (the vuln-scan gate stops for it)")
        write_empty_sbom(out_dir / "project.cdx.json")
        print(f"sbom: wrote {SBOM_DIR / 'project.cdx.json'}")
        return EXIT_PASS

    for pack in packs:
        out = out_dir / f"{pack}.cdx.json"
        if pack == "java":
            make_java_sbom(root, out)
        else:
            make_cdxgen_sbom(root, out, "python" if pack == "python" else "js")
        print(f"sbom: wrote {out.relative_to(root)}")
    print(f"sbom: PASS ({len(packs)} pack(s): {', '.join(packs)})")
    return EXIT_PASS


if __name__ == "__main__":
    main_wrapper(main)
