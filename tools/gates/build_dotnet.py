# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""Gate build-dotnet: the dotnet projects build in Release with 0 warnings
(feat-6-gate-improvement-1-2-0, task 140.120; REQ-007; the GraphMgr dotnet trio as the
model, packs/dotnet/README.md).

What the gate does:

  1. It detects the dotnet projects at the root of the repository (the dead-code
     detection markers): the solutions (*.sln, *.slnx), else the projects (*.csproj).
     A repository without a marker has no dotnet project; the gate passes with an
     informational line (the dead-code "no language" pattern) - this repository is
     python-only, the gate passes here vacuously.
  2. For every anchor it runs the locked restore (`dotnet restore --locked-mode
     <anchor>`; the lock file packages.lock.json is committed - the GraphMgr model),
     then `dotnet build <anchor> -c Release --no-restore /warnaserror`: Release
     configuration, warnings as errors (the GraphMgr model; Directory.Build.props may
     set TreatWarningsAsErrors, the switch makes the gate self-contained).

The toolchain is the .NET SDK of global.json (the dotnet pack documents it; the setup
action of a consuming repository installs it). The exit codes are the house contract:
0 pass, 1 a finding (the build fails or a warning became an error), 2 an operational
error (dotnet missing, a failed locked restore).

Usage: uv run --frozen python tools/gates/build_dotnet.py [--root DIR]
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
        print("usage: build_dotnet.py [--root DIR]")
        return EXIT_ERROR

    projects = anchors(root)
    names = ", ".join(anchor.name for anchor in projects) if projects else "none"
    print(f"build-dotnet: dotnet anchors at the root of {root}: {names}")
    if not projects:
        print("build-dotnet: no dotnet project at the root; there is no dotnet code to build (the gate passes)")
        return EXIT_PASS
    if shutil.which("dotnet") is None:
        raise GateError("dotnet is not installed (the gate runs `dotnet restore --locked-mode` and `dotnet build`)")

    for anchor in projects:
        code = run(["dotnet", "restore", "--locked-mode", anchor.name], cwd=root)
        if code != 0:
            raise GateError(
                f"`dotnet restore --locked-mode {anchor.name}` ended with exit code {code}; the locked restore "
                "failed (is packages.lock.json committed and current? packs/dotnet/README.md)"
            )
        code = run(["dotnet", "build", anchor.name, "-c", "Release", "--no-restore", "/warnaserror"], cwd=root)
        if code != 0:
            print(
                f"build-dotnet: RESULT: STOP. `dotnet build {anchor.name} -c Release /warnaserror` failed "
                "(the build must be green with 0 warnings; packs/dotnet/README.md)."
            )
            return EXIT_FAIL
    print("build-dotnet: RESULT: PASS. the projects build in Release with 0 warnings.")
    return EXIT_PASS


if __name__ == "__main__":
    main_wrapper(main)
