# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""Recipe property-test-java: the property tests of the java project with jqwik
(feat-6-gate-improvement-1-2-0, task 150.110; REQ-008; the SpecMgrDemo model,
packs/java/README.md).

An OPT-IN recipe, not a per-PR gate: the plan calls the property tests recipes; a
consuming repository that adopts them runs them on the cadence it picks (the nightly
or manual cadence of the mutation recipes is the model; this repository carries no java
project, the recipe passes here vacuously).

What the recipe does:

  1. It detects the java project at the root of the repository (the dead-code detection
     markers): pom.xml -> the Maven anchor; build.gradle or build.gradle.kts -> a
     Gradle marker. A repository without a marker has no java project; the recipe passes
     with an informational line (the dead-code "no language" pattern).
  2. The toolchain of the java pack is the Maven Wrapper (./mvnw pins Maven; the pack
     documents it). A Gradle marker without a pom.xml stops the recipe (exit 2).
  3. The recipe verifies first that the pom carries jqwik (the property-test tool of
     the java pack; the roe-manifest precedent: a missing tooling pin is an operational
     error with guidance, never a silent pass).
  4. It runs the property tests: `./mvnw --batch-mode --no-transfer-progress
     test -Dtest=*PropertyTest` (the SpecMgrDemo convention: the property-test classes
     carry the PropertyTest suffix, and surefire runs the named pattern; the jqwik
     engine of the JUnit Platform runs them).

The exit codes are the house contract: 0 pass, 1 a finding (a property test fails or
the run does not find the property tests), 2 an operational error (no Maven Wrapper, a
Gradle-only repository, jqwik not wired in, the run failed to run).

The classification of a non-zero Maven result (decision D31, the contract of
_lib.run_mvnw): the gate captures the wrapper output; a failing property test (the
surefire summary, "There are test failures") or no test matching the PropertyTest pattern
("No tests matching pattern ... were executed", the finding the docstring above names) is
a finding (exit 1); an operational failure to run - dependency resolution, a plugin or
glue execution error, a wrapper failure, or a result whose output carries no violation
marker at all - is a GateError (exit 2). The operational markers win over the violation
markers: a run that did not complete cleanly does not produce a trustworthy finding.

Usage: uv run --frozen python tools/gates/property_test_java.py [--root DIR]
  --root: the repository to check (default: this repository; the tests use fixture
    trees and runtime-built scratch repos).
"""

from pathlib import Path

from _lib import (
    EXIT_ERROR,
    EXIT_FAIL,
    EXIT_PASS,
    REPO_ROOT,
    GateError,
    main_wrapper,
    run_mvnw,
)

# The Maven Wrapper invocation (the toolchain of the java pack; the batch flags keep the
# CI output readable - the SpecMgrDemo model).
MVNW = "./mvnw"
MVNW_FLAGS = ("--batch-mode", "--no-transfer-progress")
# The property-test tool of the java pack and the class-name convention of its tests
# (the SpecMgrDemo convention: the property-test classes carry the PropertyTest suffix).
JQWIK = "jqwik"
PROPERTY_TEST_PATTERN = "-Dtest=*PropertyTest"

GRADLE_MARKERS = ("build.gradle", "build.gradle.kts")

# The violation markers of the run (decision D31): a failing property test (the surefire
# summary) and the run without a property test (surefire 3.2.5: 'No tests matching pattern
# "*PropertyTest" were executed!', verified 2026-12-29) are findings.
PROPERTY_VIOLATIONS = (
    r"There are test failures",
    r"Tests run: \d+, Failures: [1-9]",
    r"Tests run: \d+, Failures: \d+, Errors: [1-9]",
    r"No tests matching pattern",
)


def build_anchor(root: Path) -> str | None:
    """Return the java build anchor at the root: 'maven' (pom.xml), 'gradle', or None."""
    if (root / "pom.xml").is_file():
        return "maven"
    if any((root / marker).is_file() for marker in GRADLE_MARKERS):
        return "gradle"
    return None


def jqwik_configured(root: Path) -> bool:
    """True when the pom references jqwik (the property-test tool of the pack)."""
    try:
        pom = (root / "pom.xml").read_text(encoding="utf-8")
    except OSError as error:
        raise GateError(f"cannot read the pom.xml: {error}") from error
    return JQWIK in pom


def main(argv: list[str]) -> int:
    root = REPO_ROOT
    if argv[:1] == ["--root"] and len(argv) == 2:
        root = Path(argv[1]).resolve()
        if not root.is_dir():
            raise GateError(f"{root} is not a directory")
    elif argv:
        print("usage: property_test_java.py [--root DIR]")
        return EXIT_ERROR

    anchor = build_anchor(root)
    print(f"property-test-java: java build anchor at the root of {root}: {anchor or 'none'}")
    if anchor is None:
        print(
            "property-test-java: no java project at the root; there are no java property tests to run "
            "(the recipe passes)"
        )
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
    if not jqwik_configured(root):
        raise GateError(
            f"the pom does not reference {JQWIK}; the property-test recipe runs the jqwik tests "
            f"(`{MVNW} test {PROPERTY_TEST_PATTERN}`) - wire jqwik into the pom (packs/java/README.md)"
        )

    command = [MVNW, *MVNW_FLAGS, "test", PROPERTY_TEST_PATTERN]
    print(f"property-test-java: the property tests (jqwik): `{' '.join(command)}`")
    code = run_mvnw(command, cwd=root, gate="property-test-java", violations=PROPERTY_VIOLATIONS)
    if code == EXIT_FAIL:
        print(
            "property-test-java: RESULT: STOP. the property tests are not green (the jqwik properties must hold; "
            "the recipe expects the property-test classes with the PropertyTest suffix - packs/java/README.md)."
        )
        return EXIT_FAIL
    print("property-test-java: RESULT: PASS. the property tests pass.")
    return EXIT_PASS


if __name__ == "__main__":
    main_wrapper(main)
