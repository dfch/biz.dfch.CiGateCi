# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""Gate coverage-python: the coverage report of the python pack, report-first
(feat-6-gate-improvement-1-2-0, task 150.100; REQ-008; the SpecMgrDemo report-first
model, packs/python/README.md).

What the gate does:

  1. It detects the python project at the root of the repository (the dead-code
     detection markers): pyproject.toml or uv.lock. A repository without a marker has
     no python project; the gate passes with an informational line (the dead-code "no
     language" pattern) - this repository carries pyproject.toml, the gate runs here.
  2. It runs the repository's pytest suite under coverage.py (COVERAGE_VERSION of
     tools/versions.env, the pinned version: the gate runs
     `uv run --frozen --with coverage==<version>` in the project environment - NOT uvx
     (the vulture pattern pins a uvx invocation; this pin runs through the project
     environment), so the repository's own locked pytest runs under it). The suite must
     be green: a red suite stops the gate (exit 1).
  3. It makes the report (the deliverable): build/coverage/coverage.json (the numbers
     the threshold reads), build/coverage/html/ (the HTML report) and the terminal
     numbers on the console. The folder is in .gitignore through build/.
  4. REPORT-FIRST (the plan, REQ-008): no threshold at adoption. A consuming
     repository sets the threshold from its measured baseline: one line
     `python <percent>` in tools/coverage/thresholds.txt; with a threshold the gate
     fails (exit 1) when the measured line coverage is below it. Without a line the
     gate makes the report and passes.

The exit codes are the house contract: 0 pass, 1 a finding (the suite is red or the
coverage is below the threshold), 2 an operational error (pytest missing, coverage.py
missing, the report not made, a wrong thresholds file).

Usage: uv run --frozen python tools/gates/coverage_python.py [--root DIR]
  --root: the repository to check (default: this repository; the tests use fixture
    trees and runtime-built scratch repos).
"""

import json
import re
import shutil
from pathlib import Path

from _lib import (
    EXIT_ERROR,
    EXIT_FAIL,
    EXIT_PASS,
    REPO_ROOT,
    VERSIONS_FILE,
    GateError,
    coverage_threshold,
    main_wrapper,
    read_versions,
    run,
    version,
)

# The detection markers of the python pack (the dead-code detection of dead_code.py).
PYTHON_MARKERS = ("pyproject.toml", "uv.lock")

# The report folder (the build convention of the standard: build/sbom, build/tools).
REPORT_DIR = Path("build") / "coverage"

# pytest exit codes: 0 all passed, 1 tests failed, 5 no tests collected. Every other
# code is a run failure (an interruption, an internal error, a usage error).
PYTEST_FAILED = 1
PYTEST_NO_TESTS = 5

EXACT_VERSION = re.compile(r"[0-9]+(?:\.[0-9]+){1,3}")


def project(root: Path) -> bool:
    """True when the repository carries a python project (a pyproject.toml or a uv.lock)."""
    return any((root / marker).is_file() for marker in PYTHON_MARKERS)


def uv_command(root: Path, coverage_version: str) -> list[str]:
    """The `uv run` command that runs a coverage command in the project environment."""
    return ["uv", "run", "--frozen", "--with", f"coverage=={coverage_version}", "--"]


def measure(root: Path, coverage_version: str) -> float | None:
    """Run the suite under coverage.py and make the report; return the line coverage.

    None means the suite is red (the report of a red suite is not a result; main stops).
    """
    check = run(["uv", "run", "--frozen", "python", "-c", "import pytest"], cwd=root)
    if check != 0:
        raise GateError(
            "pytest is not installed in the project environment; the coverage gate runs the pytest suite "
            "(add pytest to the dev dependency group and run `uv lock`; packs/python/README.md)"
        )
    command = uv_command(root, coverage_version)
    code = run([*command, "python", "-m", "coverage", "run", "-m", "pytest"], cwd=root)
    if code == PYTEST_FAILED:
        print(
            "coverage-python: RESULT: STOP. the pytest suite is red (the coverage report is made from a green "
            "suite; fix the failing tests first)."
        )
        return None
    if code == PYTEST_NO_TESTS:
        raise GateError(
            "pytest collected no tests; the coverage gate reports the suite of the repository (wire the tests; "
            "packs/python/README.md)"
        )
    if code != 0:
        raise GateError(f"the coverage run ended with exit code {code} (the run must be green)")

    report_dir = root / REPORT_DIR
    if report_dir.exists():
        shutil.rmtree(report_dir)  # no old report can pass for the new one
    report_dir.mkdir(parents=True)
    if run([*command, "python", "-m", "coverage", "json", "-o", str(report_dir / "coverage.json")], cwd=root) != 0:
        raise GateError("the JSON report of coverage.py was not made (build/coverage/coverage.json)")
    if run([*command, "python", "-m", "coverage", "html", "-d", str(report_dir / "html")], cwd=root) != 0:
        raise GateError("the HTML report of coverage.py was not made (build/coverage/html/)")

    try:
        data = json.loads((report_dir / "coverage.json").read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise GateError(f"cannot read the coverage report {report_dir / 'coverage.json'}: {error}") from error
    totals = data.get("totals") if isinstance(data, dict) else None
    percent = totals.get("percent_covered") if isinstance(totals, dict) else None
    if not isinstance(percent, (int, float)):
        raise GateError(f"the coverage report has no line coverage (the totals of {report_dir / 'coverage.json'})")
    return float(percent)


def main(argv: list[str]) -> int:
    root = REPO_ROOT
    if argv[:1] == ["--root"] and len(argv) == 2:
        root = Path(argv[1]).resolve()
        if not root.is_dir():
            raise GateError(f"{root} is not a directory")
    elif argv:
        print("usage: coverage_python.py [--root DIR]")
        return EXIT_ERROR

    markers = [marker for marker in PYTHON_MARKERS if (root / marker).is_file()]
    print(f"coverage-python: python project at the root of {root}: {', '.join(markers) if markers else 'none'}")
    if not project(root):
        print("coverage-python: no python project at the root; there is no python code to cover (the gate passes)")
        return EXIT_PASS

    versions = read_versions(root / VERSIONS_FILE)
    coverage_version = version(versions, "COVERAGE_VERSION")
    if not EXACT_VERSION.fullmatch(coverage_version):
        raise GateError(f"COVERAGE_VERSION is not an exact version: '{coverage_version}'")

    print(f"coverage-python: the pytest suite under coverage.py {coverage_version} (uv run --frozen --with)")
    measured = measure(root, coverage_version)
    if measured is None:
        return EXIT_FAIL
    print(
        f"coverage-python: line coverage: {measured:.2f}% "
        f"(the report: {REPORT_DIR}/coverage.json and {REPORT_DIR}/html/)"
    )

    threshold = coverage_threshold(root, "python")
    if threshold is None:
        print(
            "coverage-python: RESULT: PASS. report-first: no threshold is set for the python pack; the report is "
            "the deliverable (a consuming repository sets `python <percent>` in tools/coverage/thresholds.txt from "
            "its measured baseline; packs/python/README.md)."
        )
        return EXIT_PASS
    if measured < threshold:
        print(
            f"coverage-python: RESULT: STOP. the line coverage {measured:.2f}% is below the threshold {threshold:.2f}% "
            "(tools/coverage/thresholds.txt; the threshold is set from the measured baseline - lower it or raise "
            "the coverage; packs/python/README.md)."
        )
        return EXIT_FAIL
    print(
        f"coverage-python: RESULT: PASS. the line coverage {measured:.2f}% is at or above the threshold "
        f"{threshold:.2f}% (tools/coverage/thresholds.txt)."
    )
    return EXIT_PASS


if __name__ == "__main__":
    main_wrapper(main)
