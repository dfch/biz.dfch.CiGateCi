# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""Recipe mutation-java: the mutation tests of the java project with PIT
(feat-6-gate-improvement-1-2-0, task 150.130; REQ-008; the SpecMgrDemo model,
packs/java/README.md).

An OPT-IN recipe with a NIGHTLY OR MANUAL cadence - NOT a per-PR gate (the plan pins
the cadence, REQ-008: "nightly or manual cadence, not a per-PR gate"; the standard
ships the recipe and a consuming repository wires the cadence into its own CI - this
repository carries no java project, the recipe passes here vacuously).

What the recipe does:

  1. It detects the java project at the root of the repository (the dead-code detection
     markers): pom.xml -> the Maven anchor; build.gradle or build.gradle.kts -> a
     Gradle marker. A repository without a marker has no java project; the recipe passes
     with an informational line (the dead-code "no language" pattern).
  2. The toolchain of the java pack is the Maven Wrapper (./mvnw pins Maven; the pack
     documents it). A Gradle marker without a pom.xml stops the recipe (exit 2).
  3. One run of ./mvnw starts the PIT goal (PIT_VERSION of tools/versions.env, the
     pinning rule of the java-pack Maven plugins - the CYCLONEDX_MAVEN_PLUGIN_VERSION
     pattern; the SpecMgrDemo mutation-backend model): the phase test-compile, then
     `org.pitest:pitest-maven:<version>:mutationCoverage`. PIT mutates the compiled
     classes of the module and runs the target tests of the pom on each mutant. The run
     must be green: a red run stops the recipe (exit 1).
  4. It makes the report (the deliverable): target/pit-reports/ (index.html and
     mutations.xml - the PIT defaults; the consuming repository keeps the folder out of
     git, through target/) and prints the mutation counts of the XML report. A project
     without test source roots is skipped by PIT: the run is green without a report,
     and the recipe prints an informational line (the report cadence needs the tests
     of the module; packs/java/README.md documents the pom wiring).

The exit codes are the house contract: 0 pass (the PIT run is green - a project without
test source roots is skipped by PIT: the run is green without a report, the recipe prints
an informational line and passes, it is not an error), 1 a finding (the PIT run is red -
the target tests fail without mutation: "Mutation testing requires a green suite"), 2 an
operational error (no Maven Wrapper, a Gradle-only repository, the run failed to run, the
PIT report cannot be read).

The classification of a non-zero Maven result (decision D31, the contract of
_lib.run_mvnw): the gate captures the wrapper output; a PIT red run ("did not pass without
mutation", "Mutation testing requires a green suite" - the pitest.org contract) or a
compile error is a finding (exit 1); an operational failure to run - dependency resolution,
a plugin execution error (PIT could not run any tests: the test-library plugin is not
wired, the coverage minion crashed), a wrapper failure, or a result whose output carries no
violation marker at all - is a GateError (exit 2). The operational markers win over the
violation markers: a run that did not complete cleanly does not produce a trustworthy
finding.

Usage: uv run --frozen python tools/gates/mutation_java.py [--root DIR]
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

# The PIT report folder (the plugin default; the SpecMgrDemo model).
REPORT_DIR = Path("target") / "pit-reports"

# The violation markers of the run (decision D31): the run is test-compile plus the PIT
# goal; a compile error and the PIT red-run contract ("N tests did not pass without
# mutation when calculating line coverage. Mutation testing requires a green suite", the
# pitest.org quickstart) are findings. The markers were verified against the PIT
# documentation 2026-12-29 (the coverage minion cannot run on the JDKs of this machine,
# the red-run output could not be captured locally).
MUTATION_VIOLATIONS = (
    r"COMPILATION ERROR",
    r"Compilation failure",
    r"did not pass without mutation",
    r"Mutation testing requires a green suite",
    r"There are test failures",
)

EXACT_VERSION = re.compile(r"[0-9]+(?:\.[0-9]+){1,3}")


def build_anchor(root: Path) -> str | None:
    """Return the java build anchor at the root: 'maven' (pom.xml), 'gradle', or None."""
    if (root / "pom.xml").is_file():
        return "maven"
    if any((root / marker).is_file() for marker in GRADLE_MARKERS):
        return "gradle"
    return None


def mutation_counts(report: Path) -> tuple[int, int]:
    """Return (mutations, survived) of the PIT mutations.xml report, or stop."""
    try:
        root = ET.parse(report).getroot()
    except (OSError, ET.ParseError) as error:
        raise GateError(f"cannot read the PIT report {report}: {error}") from error
    mutations = root.findall("mutation")
    survived = sum(1 for mutation in mutations if mutation.get("status") == "SURVIVED")
    return len(mutations), survived


def main(argv: list[str]) -> int:
    root = REPO_ROOT
    if argv[:1] == ["--root"] and len(argv) == 2:
        root = Path(argv[1]).resolve()
        if not root.is_dir():
            raise GateError(f"{root} is not a directory")
    elif argv:
        print("usage: mutation_java.py [--root DIR]")
        return EXIT_ERROR

    anchor = build_anchor(root)
    print(f"mutation-java: java build anchor at the root of {root}: {anchor or 'none'}")
    if anchor is None:
        print("mutation-java: no java project at the root; there is no java code to mutate (the recipe passes)")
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
    pit_version = version(versions, "PIT_VERSION")
    if not EXACT_VERSION.fullmatch(pit_version):
        raise GateError(f"PIT_VERSION is not an exact version: '{pit_version}'")

    report_dir = root / REPORT_DIR
    if report_dir.exists():
        shutil.rmtree(report_dir)  # no old report can pass for the new one

    goal = f"org.pitest:pitest-maven:{pit_version}:mutationCoverage"
    command = [MVNW, *MVNW_FLAGS, "test-compile", goal]
    print(f"mutation-java: the mutation tests (PIT {pit_version}, nightly or manual cadence): `{' '.join(command)}`")
    code = run_mvnw(command, cwd=root, gate="mutation-java", violations=MUTATION_VIOLATIONS)
    if code == EXIT_FAIL:
        print(
            "mutation-java: RESULT: STOP. the PIT run is not green (the target tests must pass on the mutants "
            "and the build must compile; packs/java/README.md)."
        )
        return EXIT_FAIL

    mutations_xml = report_dir / "mutations.xml"
    if not mutations_xml.is_file() or mutations_xml.stat().st_size == 0:
        print(
            "mutation-java: RESULT: PASS. the PIT run is green; PIT made no report (a project without test "
            "source roots is skipped - the mutation cadence needs the tests of the module; the pom wiring: "
            "packs/java/README.md)."
        )
        return EXIT_PASS
    mutations, survived = mutation_counts(mutations_xml)
    print(
        f"mutation-java: the report is made: {REPORT_DIR}/index.html and {REPORT_DIR}/mutations.xml: "
        f"{mutations} mutation(s), {survived} survived"
    )
    print(
        "mutation-java: RESULT: PASS. the mutation run is green (the report is the deliverable; the mutation "
        "score is a measure of the test suite, not a gate of the pull request - the cadence is nightly or "
        "manual; packs/java/README.md)."
    )
    return EXIT_PASS


if __name__ == "__main__":
    main_wrapper(main)
