# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""Gate test-js-ts: the unit tests of the js-ts project pass (feat-6-gate-improvement-1-2-0,
task 140.120; REQ-007; the GraphMgr dotnet trio as the model, packs/js-ts/README.md).

What the gate does:

  1. It detects the js-ts project at the root of the repository (the dead-code detection
     marker): package.json. A repository without the marker has no js-ts project; the
     gate passes with an informational line (the dead-code "no language" pattern) -
     this repository is python-only, the gate passes here vacuously.
  2. The toolchain of the js-ts pack is pnpm (the pack documents it). The gate makes
     the locked install (`pnpm install --frozen-lockfile --ignore-scripts`; the lock
     file pnpm-lock.yaml is committed - the "locked restore" of the GraphMgr model)
     and then runs the unit tests: `pnpm exec vitest run` (the test-unit recipe of the
     js-ts pack; Vitest is a consumer-side pin - the repository pins it in its
     package.json and pnpm-lock.yaml, decision D26(c); tools/versions.env carries no
     VITEST_VERSION key). The gate verifies first that package.json carries vitest (the
     roe-manifest precedent: a missing tooling pin is an operational error with guidance,
     never a silent pass).

The exit codes are the house contract: 0 pass, 1 a finding (a test fails), 2 an
operational error (pnpm missing, no lock file, vitest not wired in, the install
failed).

Usage: uv run --frozen python tools/gates/test_js_ts.py [--root DIR]
  --root: the repository to check (default: this repository; the tests use fixture
    trees and runtime-built scratch repos).
"""

import json
import shutil
from pathlib import Path
from typing import Any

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
# The test runner of the js-ts pack (the test-unit recipe of the pack: pnpm vitest run).
VITEST = "vitest"


def project(root: Path) -> bool:
    """True when the repository carries a js-ts project (package.json at the root)."""
    return (root / "package.json").is_file()


def package(root: Path) -> dict[str, Any]:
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


def main(argv: list[str]) -> int:
    root = REPO_ROOT
    if argv[:1] == ["--root"] and len(argv) == 2:
        root = Path(argv[1]).resolve()
        if not root.is_dir():
            raise GateError(f"{root} is not a directory")
    elif argv:
        print("usage: test_js_ts.py [--root DIR]")
        return EXIT_ERROR

    print(f"test-js-ts: js-ts project at the root of {root}: {'package.json' if project(root) else 'none'}")
    if not project(root):
        print("test-js-ts: no js-ts project at the root; there is no js-ts code to test (the gate passes)")
        return EXIT_PASS
    check_toolchain(root)
    data = package(root)
    dependencies: set[str] = set()
    for key in ("dependencies", "devDependencies"):
        value = data.get(key)
        if isinstance(value, dict):
            dependencies.update(str(name) for name in value)
    if VITEST not in dependencies:
        raise GateError(
            f"the package.json has no {VITEST} dependency; the test gate runs `{PNPM} exec {VITEST} run` "
            f"(the test runner of the pack - the repository pins it in package.json and pnpm-lock.yaml; "
            f"packs/js-ts/README.md)"
        )

    code = run([PNPM, *INSTALL_ARGS], cwd=root)
    if code != 0:
        raise GateError(
            f"`{PNPM} {' '.join(INSTALL_ARGS)}` ended with exit code {code}; the locked install failed "
            "(is pnpm-lock.yaml committed and current? packs/js-ts/README.md)"
        )
    code = run([PNPM, "exec", VITEST, "run"], cwd=root)
    if code != 0:
        print(
            "test-js-ts: RESULT: STOP. `pnpm exec vitest run` failed (the unit tests must be green; "
            "packs/js-ts/README.md)."
        )
        return EXIT_FAIL
    print("test-js-ts: RESULT: PASS. the unit tests pass.")
    return EXIT_PASS


if __name__ == "__main__":
    main_wrapper(main)
