# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""Recipe mutation-js-ts: the mutation tests of the js-ts project with Stryker
(feat-6-gate-improvement-1-2-0, task 150.130; REQ-008; the SpecMgrDemo model,
packs/js-ts/README.md).

An OPT-IN recipe with a NIGHTLY OR MANUAL cadence - NOT a per-PR gate (the plan pins
the cadence, REQ-008: "nightly or manual cadence, not a per-PR gate"; the standard
ships the recipe and a consuming repository wires the cadence into its own CI - this
repository is python-only, the recipe passes here vacuously).

What the recipe does:

  1. It detects the js-ts project at the root of the repository (the dead-code
     detection marker): package.json. A repository without the marker has no js-ts
     project; the recipe passes with an informational line (the dead-code "no language"
     pattern).
  2. The toolchain of the js-ts pack is pnpm (the pack documents it): the locked
     install (`pnpm install --frozen-lockfile --ignore-scripts`; the pnpm-lock.yaml is
     committed - the "locked restore" of the GraphMgr model).
  3. The recipe verifies first that the package carries Stryker
     (@stryker-mutator/core - the tool of the js-ts pack; the versions are the ones of
     the repository - the js-ts pack pins its npm packages in package.json and
     pnpm-lock.yaml) and that the repository wires the mutation run into
     stryker.config.json (the config carries the mutated scope, the test runner and
     the report files - the SpecMgrDemo model; a missing tooling pin is an operational
     error with guidance, never a silent pass).
  4. It runs the mutation tests: `pnpm exec stryker run` (the config makes the report -
     the SpecMgrDemo model writes it into mutation-report/; the consuming repository
     keeps the folder out of git). The mutation score is a measure of the test suite,
     not a gate of the pull request: a green run passes, a red run stops (exit 1).

The exit codes are the house contract: 0 pass, 1 a finding (the Stryker run is red),
2 an operational error (pnpm missing, no lock file, the wiring missing, a failed
install).

Usage: uv run --frozen python tools/gates/mutation_js_ts.py [--root DIR]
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
# The mutation tool of the js-ts pack and its config file (the SpecMgrDemo model).
STRYKER = "stryker"
STRYKER_PACKAGE = "@stryker-mutator/core"
STRYKER_CONFIG = Path("stryker.config.json")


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
        print("usage: mutation_js_ts.py [--root DIR]")
        return EXIT_ERROR

    print(f"mutation-js-ts: js-ts project at the root of {root}: {'package.json' if project(root) else 'none'}")
    if not project(root):
        print("mutation-js-ts: no js-ts project at the root; there is no js-ts code to mutate (the recipe passes)")
        return EXIT_PASS
    check_toolchain(root)
    if STRYKER_PACKAGE not in dependencies(package(root)):
        raise GateError(
            f"the package.json has no {STRYKER_PACKAGE} dependency (the mutation tool of the js-ts pack; add it "
            f"and the test-runner plugin at the version the repository pins - packs/js-ts/README.md)"
        )
    if not (root / STRYKER_CONFIG).is_file():
        raise GateError(
            f"the repository has no {STRYKER_CONFIG} (the mutation run needs the Stryker config: the mutated "
            f"scope, the test runner and the report files - the SpecMgrDemo model; packs/js-ts/README.md)"
        )

    code = run([PNPM, *INSTALL_ARGS], cwd=root)
    if code != 0:
        raise GateError(
            f"`{PNPM} {' '.join(INSTALL_ARGS)}` ended with exit code {code}; the locked install failed "
            "(is pnpm-lock.yaml committed and current? packs/js-ts/README.md)"
        )
    command = [PNPM, "exec", STRYKER, "run"]
    print(f"mutation-js-ts: the mutation tests (Stryker, nightly or manual cadence): `{' '.join(command)}`")
    code = run(command, cwd=root)
    if code != 0:
        print(
            "mutation-js-ts: RESULT: STOP. the Stryker run is not green (the mutation tests must run and the "
            "config must be valid; packs/js-ts/README.md)."
        )
        return EXIT_FAIL
    print(
        "mutation-js-ts: RESULT: PASS. the mutation run is green; the report is made as the stryker.config.json "
        "configures it (the SpecMgrDemo model: mutation-report/mutation.html and mutation.json - the mutation "
        "score is a measure of the test suite, not a gate of the pull request; the cadence is nightly or manual; "
        "packs/js-ts/README.md)."
    )
    return EXIT_PASS


if __name__ == "__main__":
    main_wrapper(main)
