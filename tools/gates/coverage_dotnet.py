# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""Gate coverage-dotnet: the coverage report of the dotnet pack with coverlet,
report-first (feat-6-gate-improvement-1-2-0, task 150.100; REQ-008; the SpecMgrDemo
report-first model, packs/dotnet/README.md).

What the gate does:

  1. It detects the dotnet projects at the root of the repository (the dead-code
     detection markers): the solutions (*.sln, *.slnx), else the projects (*.csproj).
     A repository without a marker has no dotnet project; the gate passes with an
     informational line (the dead-code "no language" pattern) - this repository is
     python-only, the gate passes here vacuously.
  2. For every anchor it runs the locked restore (`dotnet restore --locked-mode
     <anchor>`; the lock file packages.lock.json is committed - the GraphMgr model),
     then the tests with the coverlet collector: `dotnet test <anchor> -c Release
     --no-restore --collect:XPlat Code Coverage`. The test projects carry
     coverlet.collector (the SDK templates wire it by default; the version is the one
     of the repository - the dotnet pack pins its NuGet references in the csproj). The
     suite must be green: a red suite stops the gate (exit 1).
  3. It makes the report (the deliverable): the coverage.cobertura.xml files under
     TestResults/ (the collector output; the consuming repository keeps the folder out
     of git) and prints the line coverage of every report and the aggregate.
  4. REPORT-FIRST (the plan, REQ-008): no threshold at adoption. A consuming
     repository sets the threshold from its measured baseline: one line
     `dotnet <percent>` in tools/coverage/thresholds.txt; with a threshold the gate
     fails (exit 1) when the aggregate line coverage is below it.

The exit codes are the house contract: 0 pass, 1 a finding (the suite is red or the
coverage is below the threshold), 2 an operational error (dotnet missing, a failed
locked restore, no coverage report made, a wrong thresholds file).

Usage: uv run --frozen python tools/gates/coverage_dotnet.py [--root DIR]
  --root: the repository to check (default: this repository; the tests use fixture
    trees and runtime-built scratch repos).
"""

import shutil
import xml.etree.ElementTree as ET
from pathlib import Path

from _lib import (
    EXIT_ERROR,
    EXIT_FAIL,
    EXIT_PASS,
    REPO_ROOT,
    GateError,
    coverage_threshold,
    main_wrapper,
    run,
)

# The VSTest coverage collector of coverlet (the driver of the coverlet README; the
# SDK test templates wire coverlet.collector by default).
COLLECT = "--collect:XPlat Code Coverage"
COVERAGE_FILE = "coverage.cobertura.xml"


def anchors(root: Path) -> list[Path]:
    """Return the dotnet anchors at the root: the solutions (*.sln, *.slnx), else the projects (*.csproj)."""
    solutions = sorted([*root.glob("*.sln"), *root.glob("*.slnx")])
    if solutions:
        return solutions
    return sorted(root.glob("*.csproj"))


def cobertura_report(path: Path) -> tuple[int, int]:
    """Return (lines-covered, lines-valid) of one cobertura report, or stop."""
    try:
        root = ET.parse(path).getroot()
    except (OSError, ET.ParseError) as error:
        raise GateError(f"cannot read the coverage report {path}: {error}") from error
    try:
        covered = int(root.get("lines-covered", "0"))
        valid = int(root.get("lines-valid", "0"))
    except ValueError as error:
        raise GateError(f"the coverage report {path} has no line counters: {error}") from error
    return covered, valid


def main(argv: list[str]) -> int:
    root = REPO_ROOT
    if argv[:1] == ["--root"] and len(argv) == 2:
        root = Path(argv[1]).resolve()
        if not root.is_dir():
            raise GateError(f"{root} is not a directory")
    elif argv:
        print("usage: coverage_dotnet.py [--root DIR]")
        return EXIT_ERROR

    projects = anchors(root)
    names = ", ".join(anchor.name for anchor in projects) if projects else "none"
    print(f"coverage-dotnet: dotnet anchors at the root of {root}: {names}")
    if not projects:
        print("coverage-dotnet: no dotnet project at the root; there is no dotnet code to cover (the gate passes)")
        return EXIT_PASS
    if shutil.which("dotnet") is None:
        raise GateError("dotnet is not installed (the gate runs `dotnet restore --locked-mode` and `dotnet test`)")

    results = root / "TestResults"
    if results.exists():
        shutil.rmtree(results)  # no old report can pass for the new one

    for anchor in projects:
        code = run(["dotnet", "restore", "--locked-mode", anchor.name], cwd=root)
        if code != 0:
            raise GateError(
                f"`dotnet restore --locked-mode {anchor.name}` ended with exit code {code}; the locked restore "
                "failed (is packages.lock.json committed and current? packs/dotnet/README.md)"
            )
        command = ["dotnet", "test", anchor.name, "-c", "Release", "--no-restore", COLLECT]
        print(f"coverage-dotnet: the unit tests under coverlet: `{' '.join(command)}`")
        code = run(command, cwd=root)
        if code != 0:
            print(
                f"coverage-dotnet: RESULT: STOP. `dotnet test {anchor.name} -c Release` failed (the unit tests "
                "must be green; packs/dotnet/README.md)."
            )
            return EXIT_FAIL

    # Decision D31 (review fix D2): the aggregate is scoped to THIS run's output folder
    # (TestResults/, cleared before the run) - a stray or a stale report elsewhere in the
    # tree cannot enter the aggregate.
    reports = sorted(results.glob(f"**/{COVERAGE_FILE}")) if results.exists() else []
    if not reports:
        raise GateError(
            f"the test run was green but no {COVERAGE_FILE} was made (TestResults/ is empty): the test projects "
            "must carry coverlet.collector for the collector to run (the SDK test templates wire it by default; "
            "packs/dotnet/README.md)"
        )
    covered_total = valid_total = 0
    for report in reports:
        covered, valid = cobertura_report(report)
        covered_total += covered
        valid_total += valid
        line = f"{covered}/{valid}" if valid else "0/0 (no lines in the report)"
        print(f"coverage-dotnet: {report.relative_to(root)}: lines {line}")

    threshold = coverage_threshold(root, "dotnet")
    if threshold is None:
        print(
            "coverage-dotnet: RESULT: PASS. report-first: no threshold is set for the dotnet pack; the report is "
            "the deliverable (a consuming repository sets `dotnet <percent>` in tools/coverage/thresholds.txt from "
            "its measured baseline; packs/dotnet/README.md)."
        )
        return EXIT_PASS
    if valid_total == 0:
        print(
            f"coverage-dotnet: RESULT: STOP. the reports have no line to measure, but "
            f"tools/coverage/thresholds.txt sets the threshold {threshold:.2f}% for the dotnet pack."
        )
        return EXIT_FAIL
    measured = 100.0 * covered_total / valid_total
    if measured < threshold:
        print(
            f"coverage-dotnet: RESULT: STOP. the aggregate line coverage {measured:.2f}% is below the threshold "
            f"{threshold:.2f}% (tools/coverage/thresholds.txt; the threshold is set from the measured baseline - "
            f"lower it or raise the coverage; packs/dotnet/README.md)."
        )
        return EXIT_FAIL
    print(
        f"coverage-dotnet: RESULT: PASS. the aggregate line coverage {measured:.2f}% is at or above the threshold "
        f"{threshold:.2f}% (tools/coverage/thresholds.txt)."
    )
    return EXIT_PASS


if __name__ == "__main__":
    main_wrapper(main)
