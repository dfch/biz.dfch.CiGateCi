# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""Gate coverage-java: the coverage report of the java pack with JaCoCo, report-first
(feat-6-gate-improvement-1-2-0, task 150.100; REQ-008; the SpecMgrDemo report-first
model, packs/java/README.md).

What the gate does:

  1. It detects the java project at the root of the repository (the dead-code detection
     markers): pom.xml -> the Maven anchor; build.gradle or build.gradle.kts -> a
     Gradle marker. A repository without a marker has no java project; the gate passes
     with an informational line (the dead-code "no language" pattern) - this repository
     is python-only, the gate passes here vacuously.
  2. The toolchain of the java pack is the Maven Wrapper (./mvnw pins Maven; the pack
     documents it). A Gradle marker without a pom.xml stops the gate (exit 2), like the
     java trio.
  3. One run of ./mvnw starts the JaCoCo goals (JACOCO_VERSION of tools/versions.env,
     the pinning rule of the java-pack Maven plugins - the CYCLONEDX_MAVEN_PLUGIN_VERSION
     pattern; the SpecMgrDemo coverage-backend model): prepare-agent, the phase test
     (the unit tests of the project), report. The run must be green: a red suite stops
     the gate (exit 1).
  4. It makes the report (the deliverable): target/site/jacoco/ (index.html and
     jacoco.xml - the consuming repository keeps the folder out of git, through target/)
     and prints the LINE and BRANCH numbers of the report element.
  5. REPORT-FIRST (the plan, REQ-008): no threshold at adoption. A consuming
     repository sets the threshold from its measured baseline: one line
     `java <percent>` in tools/coverage/thresholds.txt; with a threshold the gate fails
     (exit 1) when the measured line coverage is below it.

The exit codes are the house contract: 0 pass, 1 a finding (the suite is red or the
coverage is below the threshold - a compile or a test failure in the output), 2 an
operational error (no Maven Wrapper, a Gradle-only repository, the run failed to run, the
report not made, a wrong thresholds file).

The classification of a non-zero Maven result (decision D31, the contract of
_lib.run_mvnw): the gate captures the wrapper output; a compile error or a failing test
(the surefire summary, "There are test failures") is a finding (exit 1); an operational
failure to run - dependency resolution, a JaCoCo agent or plugin execution error, a
wrapper failure, or a result whose output carries no violation marker at all - is a
GateError (exit 2). The operational markers win over the violation markers: a run that did
not complete cleanly does not produce a trustworthy finding.

Usage: uv run --frozen python tools/gates/coverage_java.py [--root DIR]
  --root: the repository to check (default: this repository; the tests use fixture
    trees and runtime-built scratch repos).
"""

import re
import shutil
import xml.etree.ElementTree as ET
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
    run_mvnw,
    version,
)

# The Maven Wrapper invocation (the toolchain of the java pack; the batch flags keep the
# CI output readable - the SpecMgrDemo model).
MVNW = "./mvnw"
MVNW_FLAGS = ("--batch-mode", "--no-transfer-progress")

# The detection and the wrapper check of the java trio (build_java.py).
GRADLE_MARKERS = ("build.gradle", "build.gradle.kts")

# The violation markers of the run (decision D31): the run is test-compile plus the test
# phase, so the compile and the surefire markers of the java trio apply.
COVERAGE_VIOLATIONS = (
    r"COMPILATION ERROR",
    r"Compilation failure",
    r"There are test failures",
    r"Tests run: \d+, Failures: [1-9]",
    r"Tests run: \d+, Failures: \d+, Errors: [1-9]",
)

# The JaCoCo report folder (the plugin default; the SpecMgrDemo model).
REPORT_DIR = Path("target") / "site" / "jacoco"

EXACT_VERSION = re.compile(r"[0-9]+(?:\.[0-9]+){1,3}")


def build_anchor(root: Path) -> str | None:
    """Return the java build anchor at the root: 'maven' (pom.xml), 'gradle', or None."""
    if (root / "pom.xml").is_file():
        return "maven"
    if any((root / marker).is_file() for marker in GRADLE_MARKERS):
        return "gradle"
    return None


def jacoco_counters(report: Path) -> dict[str, tuple[int, int]]:
    """Return the LINE and BRANCH counters of the report element of a JaCoCo XML report.

    The counters of the report element are the totals over the class set of the report
    (the package and the class counters are nested and come first in the file; the
    SpecMgrDemo numbers step reads them the same way).
    """
    try:
        root = ET.parse(report).getroot()
    except (OSError, ET.ParseError) as error:
        raise GateError(f"cannot read the JaCoCo report {report}: {error}") from error
    counters: dict[str, tuple[int, int]] = {}
    for counter in root.findall("counter"):
        kind = counter.get("type")
        if kind in ("LINE", "BRANCH"):
            counters[kind] = (int(counter.get("missed", "0")), int(counter.get("covered", "0")))
    return counters


def percent(counters: dict[str, tuple[int, int]], kind: str) -> str:
    """The `covered/total (percent)` line of one counter kind, or the zero line."""
    missed, covered = counters.get(kind, (0, 0))
    total = missed + covered
    if total == 0:
        return f"{kind}: 0/0 (no {kind.lower()} in the class set)"
    return f"{kind}: {covered}/{total} ({100.0 * covered / total:.2f}%)"


def main(argv: list[str]) -> int:
    root = REPO_ROOT
    if argv[:1] == ["--root"] and len(argv) == 2:
        root = Path(argv[1]).resolve()
        if not root.is_dir():
            raise GateError(f"{root} is not a directory")
    elif argv:
        print("usage: coverage_java.py [--root DIR]")
        return EXIT_ERROR

    anchor = build_anchor(root)
    print(f"coverage-java: java build anchor at the root of {root}: {anchor or 'none'}")
    if anchor is None:
        print("coverage-java: no java project at the root; there is no java code to cover (the gate passes)")
        return EXIT_PASS
    if anchor == "gradle":
        raise GateError(
            "a Gradle marker (build.gradle/build.gradle.kts) exists without a pom.xml; the java pack documents "
            "the Maven Wrapper as its toolchain - adapt the recipe to the Gradle wrapper or add the Maven module "
            "(packs/java/README.md)"
        )
    if not (root / "mvnw").is_file():
        raise GateError(
            "a pom.xml exists, but the repository has no Maven Wrapper ./mvnw (the toolchain of the java pack; "
            "packs/java/README.md: add ./mvnw)"
        )

    versions = read_versions(root / VERSIONS_FILE)
    jacoco_version = version(versions, "JACOCO_VERSION")
    if not EXACT_VERSION.fullmatch(jacoco_version):
        raise GateError(f"JACOCO_VERSION is not an exact version: '{jacoco_version}'")

    report_dir = root / REPORT_DIR
    if report_dir.exists():
        shutil.rmtree(report_dir)  # no old report can pass for the new one
    (root / "target" / "jacoco.exec").unlink(missing_ok=True)

    goal = f"org.jacoco:jacoco-maven-plugin:{jacoco_version}"
    command = [MVNW, *MVNW_FLAGS, f"{goal}:prepare-agent", "test", f"{goal}:report"]
    print(f"coverage-java: the unit tests under JaCoCo {jacoco_version} (the Maven Wrapper): `{' '.join(command)}`")
    code = run_mvnw(command, cwd=root, gate="coverage-java", violations=COVERAGE_VIOLATIONS)
    if code == EXIT_FAIL:
        print(
            "coverage-java: RESULT: STOP. the JaCoCo run is not green (the unit tests must pass and the report "
            "must be made; packs/java/README.md)."
        )
        return EXIT_FAIL

    xml = report_dir / "jacoco.xml"
    if not xml.is_file() or xml.stat().st_size == 0 or not (report_dir / "index.html").is_file():
        raise GateError(
            f"the JaCoCo run was green but the report is not made: {REPORT_DIR}/ needs jacoco.xml and index.html "
            "(the plugin goals ran without output; packs/java/README.md)"
        )
    counters = jacoco_counters(xml)
    print(f"coverage-java: the report is made: {REPORT_DIR}/index.html and {REPORT_DIR}/jacoco.xml")
    for kind in ("LINE", "BRANCH"):
        print(f"coverage-java: {percent(counters, kind)}")

    missed, covered = counters.get("LINE", (0, 0))
    measured = 100.0 * covered / (missed + covered) if missed + covered else None
    threshold = coverage_threshold(root, "java")
    if threshold is None:
        print(
            "coverage-java: RESULT: PASS. report-first: no threshold is set for the java pack; the report is the "
            "deliverable (a consuming repository sets `java <percent>` in tools/coverage/thresholds.txt from its "
            "measured baseline; packs/java/README.md)."
        )
        return EXIT_PASS
    if measured is None:
        print(
            f"coverage-java: RESULT: STOP. the report has no line to measure, but tools/coverage/thresholds.txt "
            f"sets the threshold {threshold:.2f}% for the java pack."
        )
        return EXIT_FAIL
    if measured < threshold:
        print(
            f"coverage-java: RESULT: STOP. the line coverage {measured:.2f}% is below the threshold {threshold:.2f}% "
            "(tools/coverage/thresholds.txt; the threshold is set from the measured baseline - lower it or raise "
            "the coverage; packs/java/README.md)."
        )
        return EXIT_FAIL
    print(
        f"coverage-java: RESULT: PASS. the line coverage {measured:.2f}% is at or above the threshold "
        f"{threshold:.2f}% (tools/coverage/thresholds.txt)."
    )
    return EXIT_PASS


if __name__ == "__main__":
    main_wrapper(main)
