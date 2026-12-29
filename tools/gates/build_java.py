# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""Gate build-java: the java project builds with the Maven Wrapper, with compiler
warnings as errors (feat-6-gate-improvement-1-2-0, task 140.120; REQ-007; the GraphMgr
dotnet trio as the model, packs/java/README.md).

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
  3. The build runs `./mvnw --batch-mode --no-transfer-progress -DskipTests
     -Dmaven.compiler.showWarnings=true -Dmaven.compiler.failOnWarning=true package`:
     the package phase (the artifact builds), the tests belong to test-java, and
     compiler warnings stop the build (the "warnings as errors" of the GraphMgr model;
     the locked toolchain is the wrapper, the pom pins the dependencies - Maven has no
     lock file).

The exit codes are the house contract: 0 pass, 1 a finding (the build fails or a
warning stopped it - a compile error in the output), 2 an operational error (a Gradle-only
repository, no Maven Wrapper, the build failed to run).

The classification of a non-zero Maven result (decision D31, the contract of
_lib.run_mvnw): the gate captures the wrapper output; a compile error (COMPILATION ERROR /
Compilation failure) is a finding (exit 1); an operational failure to run - dependency
resolution, a plugin or glue execution error (the D30 NoSuchMethodError class), a wrapper
failure, or a result whose output carries no violation marker at all - is a GateError
(exit 2). The operational markers win over the violation markers: a run that did not
complete cleanly does not produce a trustworthy finding.

Usage: uv run --frozen python tools/gates/build_java.py [--root DIR]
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
# The build invocation (the package phase, no tests; compiler warnings as errors).
BUILD_ARGS = (
    "-DskipTests",
    "-Dmaven.compiler.showWarnings=true",
    "-Dmaven.compiler.failOnWarning=true",
    "package",
)
# The violation markers of the build (decision D31): a compile error is a finding; a
# warning stopped by failOnWarning surfaces as a compile error of javac (-Werror).
BUILD_VIOLATIONS = (r"COMPILATION ERROR", r"Compilation failure")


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
        print("usage: build_java.py [--root DIR]")
        return EXIT_ERROR

    anchor = build_anchor(root)
    print(f"build-java: java build anchor at the root of {root}: {anchor or 'none'}")
    if anchor is None:
        print("build-java: no java project at the root; there is no java code to build (the gate passes)")
        return EXIT_PASS
    if anchor == "gradle":
        raise GateError(
            "a Gradle marker (build.gradle/build.gradle.kts) exists without a pom.xml; the java pack documents "
            "the Maven Wrapper as its toolchain - adapt the recipe to the Gradle wrapper or add the Maven module "
            "(packs/java/README.md)"
        )
    check_wrapper(root)

    code = run_mvnw([MVNW, *MVNW_FLAGS, *BUILD_ARGS], cwd=root, gate="build-java", violations=BUILD_VIOLATIONS)
    if code == EXIT_FAIL:
        print(
            f"build-java: RESULT: STOP. `{MVNW} package` failed (the build must be green, with compiler warnings "
            "as errors; packs/java/README.md)."
        )
        return EXIT_FAIL
    print("build-java: RESULT: PASS. the project builds with the Maven Wrapper.")
    return EXIT_PASS


if __name__ == "__main__":
    main_wrapper(main)
