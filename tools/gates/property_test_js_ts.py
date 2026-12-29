# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""Recipe property-test-js-ts: the property tests of the js-ts project with fast-check
(feat-6-gate-improvement-1-2-0, task 150.110; REQ-008; the SpecMgrDemo model,
packs/js-ts/README.md).

An OPT-IN recipe, not a per-PR gate: the plan calls the property tests recipes; a
consuming repository that adopts them runs them on the cadence it picks (the nightly
or manual cadence of the mutation recipes is the model; this repository is python-only,
the recipe passes here vacuously).

What the recipe does:

  1. It detects the js-ts project at the root of the repository (the dead-code
     detection marker): package.json. A repository without the marker has no js-ts
     project; the recipe passes with an informational line (the dead-code "no language"
     pattern).
  2. The toolchain of the js-ts pack is pnpm (the pack documents it): the locked
     install (`pnpm install --frozen-lockfile --ignore-scripts`; the pnpm-lock.yaml is
     committed - the "locked restore" of the GraphMgr model).
  3. The recipe verifies first that the package carries fast-check (the property-test
     tool of the js-ts pack) and that the repository wires its property tests into the
     `test:property` script (the trio precedent: the repository wires its own wiring -
     like the format:check and build scripts; a missing tooling pin is an operational
     error with guidance, never a silent pass).
  4. It runs the property tests: `pnpm run test:property` (the Vitest run of the
     property-test files, with fast-check as the property library - the SpecMgrDemo
     model runs the property tests through Vitest).

The exit codes are the house contract: 0 pass, 1 a finding (a property test fails),
2 an operational error (pnpm missing, no lock file, the wiring missing, a failed
install).

Usage: uv run --frozen python tools/gates/property_test_js_ts.py [--root DIR]
  --root: the repository to check (default: this repository; the tests use fixture
    trees and runtime-built scratch repos with a fake pnpm - the phase-140 pattern).
"""

import json
import shutil
from pathlib import Path

from _lib import (
    EXIT_ERROR,
    EXIT_FAIL,
    EXIT_PASS,
    REPO_ROOT,
    GateError,
    main_wrapper,
    run,
)

PNPM = "pnpm"
# The locked install of the js-ts pack (the pack recipe install; the "locked restore"
# of the GraphMgr model).
INSTALL_ARGS = ("install", "--frozen-lockfile", "--ignore-scripts")
# The property-test tool of the js-ts pack and the script the repository wires.
FAST_CHECK = "fast-check"
PROPERTY_SCRIPT = "test:property"


def project(root: Path) -> bool:
    """True when the repository carries a js-ts project (package.json at the root)."""
    return (root / "package.json").is_file()


def package(root: Path) -> dict:
    """Read the package.json of the root, or stop."""
    try:
        data = json.loads((root / "package.json").read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise GateError(f"cannot read the package.json: {error}") from error
    if not isinstance(data, dict):
        raise GateError("the package.json is not a JSON object")
    return data


def check_toolchain(root: Path) -> None:
    """Stop when the toolchain of the js-ts pack is missing (pnpm, the lock file)."""
    if shutil.which(PNPM) is None:
        raise GateError("pnpm is not installed (the toolchain of the js-ts pack; packs/js-ts/README.md)")
    if not (root / "pnpm-lock.yaml").is_file():
        raise GateError(
            "a package.json exists, but the repository has no pnpm-lock.yaml (the js-ts pack installs from "
            "the lock file; packs/js-ts/README.md: commit pnpm-lock.yaml)"
        )


def dependencies(data: dict) -> set[str]:
    """The dependency names of a package.json (dependencies and devDependencies)."""
    names: set[str] = set()
    for key in ("dependencies", "devDependencies"):
        value = data.get(key)
        if isinstance(value, dict):
            names.update(str(name) for name in value)
    return names


def main(argv: list[str]) -> int:
    root = REPO_ROOT
    if argv[:1] == ["--root"] and len(argv) == 2:
        root = Path(argv[1]).resolve()
        if not root.is_dir():
            raise GateError(f"{root} is not a directory")
    elif argv:
        print("usage: property_test_js_ts.py [--root DIR]")
        return EXIT_ERROR

    print(f"property-test-js-ts: js-ts project at the root of {root}: {'package.json' if project(root) else 'none'}")
    if not project(root):
        print(
            "property-test-js-ts: no js-ts project at the root; there are no js-ts property tests to run "
            "(the recipe passes)"
        )
        return EXIT_PASS
    check_toolchain(root)
    data = package(root)
    if FAST_CHECK not in dependencies(data):
        raise GateError(
            f"the package.json has no {FAST_CHECK} dependency (the property-test tool of the js-ts pack; add it "
            f"at the version the repository pins - packs/js-ts/README.md)"
        )
    scripts = data.get("scripts")
    scripts = scripts if isinstance(scripts, dict) else {}
    if PROPERTY_SCRIPT not in scripts:
        raise GateError(
            f"the package.json has no `{PROPERTY_SCRIPT}` script; the property-test recipe runs it "
            f"(`{PNPM} run {PROPERTY_SCRIPT}` - wire the Vitest run of the property-test files into it; "
            f"packs/js-ts/README.md)"
        )

    code = run([PNPM, *INSTALL_ARGS], cwd=root)
    if code != 0:
        raise GateError(
            f"`{PNPM} {' '.join(INSTALL_ARGS)}` ended with exit code {code}; the locked install failed "
            "(is pnpm-lock.yaml committed and current? packs/js-ts/README.md)"
        )
    command = [PNPM, "run", PROPERTY_SCRIPT]
    print(f"property-test-js-ts: the property tests (fast-check): `{' '.join(command)}`")
    code = run(command, cwd=root)
    if code != 0:
        print(
            "property-test-js-ts: RESULT: STOP. the property tests are not green (the fast-check properties "
            "must hold; packs/js-ts/README.md)."
        )
        return EXIT_FAIL
    print("property-test-js-ts: RESULT: PASS. the property tests pass.")
    return EXIT_PASS


if __name__ == "__main__":
    main_wrapper(main)
