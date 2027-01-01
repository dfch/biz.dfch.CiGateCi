# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""Gate format-dotnet: the C# code follows .editorconfig (feat-6-gate-improvement-1-2-0,
task 140.120; REQ-007; the GraphMgr dotnet trio as the model, packs/dotnet/README.md).

What the gate does:

  1. It detects the dotnet projects at the root of the repository (the dead-code
     detection markers): the solutions (*.sln, *.slnx), else the projects (*.csproj).
     A repository without a marker has no dotnet project; the gate passes with an
     informational line (the dead-code "no language" pattern) - this repository is
     python-only, the gate passes here vacuously.
  2. For every anchor it runs the locked restore (`dotnet restore --locked-mode
     <anchor>`; the lock file packages.lock.json is committed - the GraphMgr model),
     then `dotnet format <anchor> --no-restore --verify-no-changes`. The gate never
     changes a file: it fails (exit 1) when the formatter would change something.

The toolchain is the .NET SDK of global.json (the dotnet pack documents it; the setup
action of a consuming repository installs it). The exit codes are the house contract:
0 pass, 1 a finding (the formatter would change something), 2 an operational error
(dotnet missing, a failed locked restore).

Usage: uv run --frozen python tools/gates/format_dotnet.py [--root DIR]
  --root: the repository to check (default: this repository; the tests use fixture
    trees and runtime-built scratch repos).
"""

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


def anchors(root: Path) -> list[Path]:
    """Return the dotnet anchors at the root: the solutions (*.sln, *.slnx), else the projects (*.csproj)."""
    solutions = sorted([*root.glob("*.sln"), *root.glob("*.slnx")])
    if solutions:
        return solutions
    return sorted(root.glob("*.csproj"))


def main(argv: list[str]) -> int:
    root = REPO_ROOT
    if argv[:1] == ["--root"] and len(argv) == 2:
        root = Path(argv[1]).resolve()
        if not root.is_dir():
            raise GateError(f"{root} is not a directory")
    elif argv:
        print("usage: format_dotnet.py [--root DIR]")
        return EXIT_ERROR

    projects = anchors(root)
    names = ", ".join(anchor.name for anchor in projects) if projects else "none"
    print(f"format-dotnet: dotnet anchors at the root of {root}: {names}")
    if not projects:
        print("format-dotnet: no dotnet project at the root; there is no dotnet code to check (the gate passes)")
        return EXIT_PASS
    if shutil.which("dotnet") is None:
        raise GateError("dotnet is not installed (the gate runs `dotnet restore --locked-mode` and `dotnet format`)")

    for anchor in projects:
        code = run(["dotnet", "restore", "--locked-mode", anchor.name], cwd=root)
        if code != 0:
            raise GateError(
                f"`dotnet restore --locked-mode {anchor.name}` ended with exit code {code}; the locked restore "
                "failed (is packages.lock.json committed and current? packs/dotnet/README.md)"
            )
        code = run(["dotnet", "format", anchor.name, "--no-restore", "--verify-no-changes"], cwd=root)
        if code != 0:
            print(
                f"format-dotnet: RESULT: STOP. `dotnet format {anchor.name} --verify-no-changes` would change the "
                "code; run `dotnet format {anchor.name}` (it reads .editorconfig) and commit (packs/dotnet/README.md)."
            )
            return EXIT_FAIL
    print("format-dotnet: RESULT: PASS. the code follows .editorconfig.")
    return EXIT_PASS


if __name__ == "__main__":
    main_wrapper(main)
