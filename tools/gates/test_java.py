# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""Gate test-java: the unit tests of the java project pass (feat-6-gate-improvement-1-2-0,
task 140.120; REQ-007; the GraphMgr dotnet trio as the model, packs/java/README.md).

What the gate does:

  1. It detects the java project at the root of the repository (the dead-code detection
     markers): pom.xml -> the Maven anchor; build.gradle or build.gradle.kts -> a
     Gradle marker. A repository without a marker has no java project; the gate passes
     with an informational line (the dead-code "no language" pattern) - this repository
     is python-only, the gate passes here vacuously.
  2. The toolchain of the java pack is the Maven Wrapper (./mvnw pins Maven; the pack
     documents it). A Gradle marker without a pom.xml stops the gate (exit 2): the pack
     documents the Maven Wrapper, and the gate never runs an invocation it does not
     document - a Gradle repository adapts the recipe (packs/java/README.md).
  3. The test run is `./mvnw --batch-mode --no-transfer-progress test` (the test-unit
     recipe of the java pack; the JUnit Platform runs the JUnit and jqwik tests of the
     pom - the SpecMgrDemo model).

The exit codes are the house contract: 0 pass, 1 a finding (a test fails), 2 an
operational error (a Gradle-only repository, no Maven Wrapper, the run failed to run).

The classification of a non-zero Maven result (decision D31, the contract of
_lib.run_mvnw): the gate captures the wrapper output; a failing or an erroring test (the
surefire summary "Tests run: ... Failures/Errors ...", "There are test failures") is a
finding (exit 1); an operational failure to run - dependency resolution, a plugin or glue
execution error, a wrapper failure, or a result whose output carries no violation marker
at all - is a GateError (exit 2). The operational markers win over the violation markers:
a run that did not complete cleanly does not produce a trustworthy finding.

Usage: uv run --frozen python tools/gates/test_java.py [--root DIR]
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
# The violation markers of the test run (decision D31): the surefire failure summary of a
# failing test and of an erroring test (verified 2026-12-29 against surefire 3.2.5: a
# failure carries "There are test failures." and "Failures: [1-9]"; an error carries the
# summary with "Errors: [1-9]" and no "There are test failures." line).
TEST_VIOLATIONS = (
    r"There are test failures",
    r"Tests run: \d+, Failures: [1-9]",
    r"Tests run: \d+, Failures: \d+, Errors: [1-9]",
)


def build_anchor(root: Path) -> str | None:
    """Return the java build anchor at the root: 'maven' (pom.xml), 'gradle', or None."""
    if (root / "pom.xml").is_file():
        return "maven"
    if (root / "build.gradle").is_file() or (root / "build.gradle.kts").is_file():
        return "gradle"
    return None


def check_wrapper(root: Path) -> None:
    """Stop when the Maven Wrapper of the java pack toolchain is missing."""
    if not (root / "mvnw").is_file():
        raise GateError(
            "a pom.xml exists, but the repository has no Maven Wrapper ./mvnw (the toolchain of the java pack; "
            "packs/java/README.md: add ./mvnw)"
        )


def main(argv: list[str]) -> int:
    root = REPO_ROOT
    if argv[:1] == ["--root"] and len(argv) == 2:
        root = Path(argv[1]).resolve()
        if not root.is_dir():
            raise GateError(f"{root} is not a directory")
    elif argv:
        print("usage: test_java.py [--root DIR]")
        return EXIT_ERROR

    anchor = build_anchor(root)
    print(f"test-java: java build anchor at the root of {root}: {anchor or 'none'}")
    if anchor is None:
        print("test-java: no java project at the root; there is no java code to test (the gate passes)")
        return EXIT_PASS
    if anchor == "gradle":
        raise GateError(
            "a Gradle marker (build.gradle/build.gradle.kts) exists without a pom.xml; the java pack documents "
            "the Maven Wrapper as its toolchain - adapt the recipe to the Gradle wrapper or add the Maven module "
            "(packs/java/README.md)"
        )
    check_wrapper(root)

    code = run_mvnw([MVNW, *MVNW_FLAGS, "test"], cwd=root, gate="test-java", violations=TEST_VIOLATIONS)
    if code == EXIT_FAIL:
        print(f"test-java: RESULT: STOP. `{MVNW} test` failed (the unit tests must be green; packs/java/README.md).")
        return EXIT_FAIL
    print("test-java: RESULT: PASS. the unit tests pass.")
    return EXIT_PASS


if __name__ == "__main__":
    main_wrapper(main)
