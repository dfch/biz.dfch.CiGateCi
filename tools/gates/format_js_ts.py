# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""Gate format-js-ts: the JavaScript / TypeScript code follows the format check of the
project (feat-6-gate-improvement-1-2-0, task 140.120; REQ-007; the GraphMgr dotnet trio
as the model, packs/js-ts/README.md).

What the gate does:

  1. It detects the js-ts project at the root of the repository (the dead-code detection
     marker): package.json. A repository without the marker has no js-ts project; the
     gate passes with an informational line (the dead-code "no language" pattern) -
     this repository is python-only, the gate passes here vacuously.
  2. The toolchain of the js-ts pack is pnpm (the pack documents it). The gate makes
     the locked install (`pnpm install --frozen-lockfile --ignore-scripts`; the
     lock file pnpm-lock.yaml is committed - the "locked restore" of the GraphMgr
     model) and then runs the format check of the project: `pnpm run format:check`.
     The gate verifies first that package.json carries the `format:check` script (any
     formatter - prettier or another - wired by the consuming repository; the roe-
     manifest precedent: a missing tooling pin is an operational error with guidance,
     never a silent pass). The gate never changes a file: it fails (exit 1) when the
     check would change something.

The exit codes are the house contract: 0 pass, 1 a finding (the check would change
something), 2 an operational error (pnpm missing, no lock file, the script not wired
in, the install failed).

Usage: uv run --frozen python tools/gates/format_js_ts.py [--root DIR]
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
        print("usage: format_js_ts.py [--root DIR]")
        return EXIT_ERROR

    print(f"format-js-ts: js-ts project at the root of {root}: {'package.json' if project(root) else 'none'}")
    if not project(root):
        print("format-js-ts: no js-ts project at the root; there is no js-ts code to check (the gate passes)")
        return EXIT_PASS
    check_toolchain(root)
    scripts = package(root).get("scripts")
    scripts = scripts if isinstance(scripts, dict) else {}
    if "format:check" not in scripts:
        raise GateError(
            "the package.json has no `format:check` script; the format gate runs it (`pnpm run format:check` - "
            "wire the formatter of the repository, e.g. prettier, into it; packs/js-ts/README.md)"
        )

    code = run([PNPM, *INSTALL_ARGS], cwd=root)
    if code != 0:
        raise GateError(
            f"`{PNPM} {' '.join(INSTALL_ARGS)}` ended with exit code {code}; the locked install failed "
            "(is pnpm-lock.yaml committed and current? packs/js-ts/README.md)"
        )
    code = run([PNPM, "run", "format:check"], cwd=root)
    if code != 0:
        print(
            "format-js-ts: RESULT: STOP. `pnpm run format:check` failed (the formatter would change something; "
            "run the apply command of the formatter and commit - packs/js-ts/README.md)."
        )
        return EXIT_FAIL
    print("format-js-ts: RESULT: PASS. the code follows the format check.")
    return EXIT_PASS


if __name__ == "__main__":
    main_wrapper(main)
