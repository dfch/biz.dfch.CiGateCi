# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""Gate format-java: the Java code follows the formatter the pom wires in
(feat-6-gate-improvement-1-2-0, task 140.120; REQ-007; the GraphMgr dotnet trio as the
model, packs/java/README.md).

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
  3. The format check runs the Spotless check (`./mvnw --batch-mode
     --no-transfer-progress spotless:check`); the gate verifies first that the pom
     references com.diffplug.spotless:spotless-maven-plugin (the roe-manifest precedent:
     a missing tooling pin is an operational error with guidance, never a silent pass).
     The gate never changes a file: it fails (exit 1) when the formatter would change
     something.

The exit codes are the house contract: 0 pass, 1 a finding (the formatter would change
something), 2 an operational error (a Gradle-only repository, no Maven Wrapper, the
formatter not wired in, the check failed to run).

The classification of a non-zero Maven result (decision D31, the contract of
_lib.run_mvnw): the gate captures the wrapper output; a Spotless violation ("The following
files had format violations") is a finding (exit 1); an operational failure to run -
dependency resolution, a plugin or glue execution error (the D30 NoSuchMethodError class,
where the formatter itself crashed), a wrapper failure, or a result whose output carries no
violation marker at all - is a GateError (exit 2). The operational markers win over the
violation markers: a run that did not complete cleanly does not produce a trustworthy
finding.

Usage: uv run --frozen python tools/gates/format_java.py [--root DIR]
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
# The Spotless goal of the format check and the plugin id the pom must reference.
SPOTLESS_GOAL = "spotless:check"
SPOTLESS_PLUGIN = "spotless-maven-plugin"
# The violation marker of the format check (decision D31): the Spotless check failure
# names the files whose format violates the wiring ("The following files had format
# violations:"); a Spotless execution error (the D30 NoSuchMethodError class) carries no
# such line and is operational.
FORMAT_VIOLATIONS = (r"had format violations",)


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


def spotless_configured(root: Path) -> bool:
    """True when the pom references the Spotless plugin (the formatter of the format gate)."""
    try:
        pom = (root / "pom.xml").read_text(encoding="utf-8")
    except OSError as error:
        raise GateError(f"cannot read the pom.xml: {error}") from error
    return SPOTLESS_PLUGIN in pom


def main(argv: list[str]) -> int:
    root = REPO_ROOT
    if argv[:1] == ["--root"] and len(argv) == 2:
        root = Path(argv[1]).resolve()
        if not root.is_dir():
            raise GateError(f"{root} is not a directory")
    elif argv:
        print("usage: format_java.py [--root DIR]")
        return EXIT_ERROR

    anchor = build_anchor(root)
    print(f"format-java: java build anchor at the root of {root}: {anchor or 'none'}")
    if anchor is None:
        print("format-java: no java project at the root; there is no java code to check (the gate passes)")
        return EXIT_PASS
    if anchor == "gradle":
        raise GateError(
            "a Gradle marker (build.gradle/build.gradle.kts) exists without a pom.xml; the java pack documents "
            "the Maven Wrapper as its toolchain - adapt the recipe to the Gradle wrapper or add the Maven module "
            "(packs/java/README.md)"
        )
    check_wrapper(root)
    if not spotless_configured(root):
        raise GateError(
            f"the pom does not reference {SPOTLESS_PLUGIN}; the format gate runs the Spotless check "
            f"(`{MVNW} {SPOTLESS_GOAL}`) - wire the plugin into the pom (packs/java/README.md)"
        )

    code = run_mvnw([MVNW, *MVNW_FLAGS, SPOTLESS_GOAL], cwd=root, gate="format-java", violations=FORMAT_VIOLATIONS)
    if code == EXIT_FAIL:
        print(
            f"format-java: RESULT: STOP. `{MVNW} {SPOTLESS_GOAL}` failed (the formatter would change something; "
            f"run `{MVNW} spotless:apply` and commit - packs/java/README.md)."
        )
        return EXIT_FAIL
    print("format-java: RESULT: PASS. the code follows the formatter.")
    return EXIT_PASS


if __name__ == "__main__":
    main_wrapper(main)
