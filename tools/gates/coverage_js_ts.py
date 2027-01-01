# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""Gate coverage-js-ts: the coverage report of the js-ts pack with Vitest and the v8
provider, report-first (feat-6-gate-improvement-1-2-0, task 150.100; REQ-008; the
SpecMgrDemo report-first model, packs/js-ts/README.md).

What the gate does:

  1. It detects the js-ts project at the root of the repository (the dead-code
     detection marker): package.json. A repository without the marker has no js-ts
     project; the gate passes with an informational line (the dead-code "no language"
     pattern) - this repository is python-only, the gate passes here vacuously.
  2. The toolchain of the js-ts pack is pnpm (the pack documents it): the locked
     install (`pnpm install --frozen-lockfile --ignore-scripts`; the pnpm-lock.yaml is
     committed - the "locked restore" of the GraphMgr model).
  3. It runs the unit tests with the Vitest v8 coverage provider: `pnpm exec vitest
     run --coverage` (the package must carry vitest and @vitest/coverage-v8 - the
     roe-manifest precedent: a missing tooling pin is an operational error with
     guidance, never a silent pass; the versions are the ones of the repository - the
     js-ts pack pins its npm packages in package.json and pnpm-lock.yaml). The suite
     must be green: a red suite stops the gate (exit 1).
  4. It makes the report (the deliverable): coverage/ (index.html - the HTML report -
     and coverage-summary.json - the numbers the threshold reads; the consuming
     repository keeps the folder out of git) and prints the line coverage.
  5. REPORT-FIRST (the plan, REQ-008): no threshold at adoption. A consuming
     repository sets the threshold from its measured baseline: one line
     `js-ts <percent>` in tools/coverage/thresholds.txt; with a threshold the gate
     fails (exit 1) when the measured line coverage is below it.

The exit codes are the house contract: 0 pass, 1 a finding (the suite is red or the
coverage is below the threshold), 2 an operational error (pnpm missing, no lock file,
the wiring missing, the report not made, a wrong thresholds file).

Usage: uv run --frozen python tools/gates/coverage_js_ts.py [--root DIR]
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
    coverage_threshold,
    main_wrapper,
    run,
)

PNPM = "pnpm"
# The locked install of the js-ts pack (the pack recipe install; the "locked restore"
# of the GraphMgr model).
INSTALL_ARGS = ("install", "--frozen-lockfile", "--ignore-scripts")
# The test runner of the js-ts pack and its v8 coverage provider (the Vitest v8 model
# of the plan; both are dependencies of the repository).
VITEST = "vitest"
COVERAGE_PROVIDER = "@vitest/coverage-v8"
# The report folder and the summary file (the Vitest defaults; the SpecMgrDemo model).
REPORT_DIR = Path("coverage")
SUMMARY_FILE = REPORT_DIR / "coverage-summary.json"
# The coverage reporters of the run: the text table on the console, the HTML report,
# and the JSON summary the threshold reads.
REPORTERS = ("text", "html", "json-summary")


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


def measured_lines(summary: Path) -> float:
    """The line coverage (percent) of the json-summary report, or stop."""
    try:
        data = json.loads(summary.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise GateError(f"cannot read the coverage summary {summary}: {error}") from error
    total = data.get("total") if isinstance(data, dict) else None
    lines = total.get("lines") if isinstance(total, dict) else None
    percent = lines.get("pct") if isinstance(lines, dict) else None
    if not isinstance(percent, (int, float)):
        raise GateError(f"the coverage summary has no line coverage (the total.lines of {summary})")
    return float(percent)


def main(argv: list[str]) -> int:
    root = REPO_ROOT
    if argv[:1] == ["--root"] and len(argv) == 2:
        root = Path(argv[1]).resolve()
        if not root.is_dir():
            raise GateError(f"{root} is not a directory")
    elif argv:
        print("usage: coverage_js_ts.py [--root DIR]")
        return EXIT_ERROR

    print(f"coverage-js-ts: js-ts project at the root of {root}: {'package.json' if project(root) else 'none'}")
    if not project(root):
        print("coverage-js-ts: no js-ts project at the root; there is no js-ts code to cover (the gate passes)")
        return EXIT_PASS
    check_toolchain(root)
    names = dependencies(package(root))
    for required, what in ((VITEST, "the test runner"), (COVERAGE_PROVIDER, "the v8 coverage provider")):
        if required not in names:
            raise GateError(
                f"the package.json has no {required} dependency ({what} of the coverage gate; add it at the "
                f"version the repository pins - packs/js-ts/README.md)"
            )

    # Decision D31 (review fix D1): the cleanup is NARROW - the gate deletes only the two
    # report artifacts it reads (the index.html existence check and the coverage-summary.json
    # measurement), not the whole coverage/ directory: a consuming repository that keeps its
    # own coverage artifacts in coverage/ (the repo ignore rules do not cover coverage/)
    # keeps them, and no old report can pass for the new one (both artifacts are deleted
    # before the run and both are required after it).
    report_dir = root / REPORT_DIR
    for stale in (report_dir / "index.html", SUMMARY_FILE):
        stale.unlink(missing_ok=True)

    code = run([PNPM, *INSTALL_ARGS], cwd=root)
    if code != 0:
        raise GateError(
            f"`{PNPM} {' '.join(INSTALL_ARGS)}` ended with exit code {code}; the locked install failed "
            "(is pnpm-lock.yaml committed and current? packs/js-ts/README.md)"
        )
    command = [PNPM, "exec", VITEST, "run", "--coverage"]
    for reporter in REPORTERS:
        command += [f"--coverage.reporter={reporter}"]
    print(f"coverage-js-ts: the unit tests under the Vitest v8 provider: `{' '.join(command)}`")
    code = run(command, cwd=root)
    if code != 0:
        print(
            "coverage-js-ts: RESULT: STOP. the Vitest run is not green (the unit tests must pass and the report "
            "must be made; packs/js-ts/README.md)."
        )
        return EXIT_FAIL
    if not (report_dir / "index.html").is_file() or not (root / SUMMARY_FILE).is_file():
        raise GateError(
            f"the Vitest run was green but the report is not made: {REPORT_DIR}/ needs index.html and "
            f"coverage-summary.json (the coverage reporters did not run; packs/js-ts/README.md)"
        )
    measured = measured_lines(root / SUMMARY_FILE)
    print(f"coverage-js-ts: line coverage: {measured:.2f}% (the report is made: {REPORT_DIR}/index.html)")

    threshold = coverage_threshold(root, "js-ts")
    if threshold is None:
        print(
            "coverage-js-ts: RESULT: PASS. report-first: no threshold is set for the js-ts pack; the report is "
            "the deliverable (a consuming repository sets `js-ts <percent>` in tools/coverage/thresholds.txt from "
            "its measured baseline; packs/js-ts/README.md)."
        )
        return EXIT_PASS
    if measured < threshold:
        print(
            f"coverage-js-ts: RESULT: STOP. the line coverage {measured:.2f}% is below the threshold {threshold:.2f}% "
            "(tools/coverage/thresholds.txt; the threshold is set from the measured baseline - lower it or raise "
            "the coverage; packs/js-ts/README.md)."
        )
        return EXIT_FAIL
    print(
        f"coverage-js-ts: RESULT: PASS. the line coverage {measured:.2f}% is at or above the threshold "
        f"{threshold:.2f}% (tools/coverage/thresholds.txt)."
    )
    return EXIT_PASS


if __name__ == "__main__":
    main_wrapper(main)
