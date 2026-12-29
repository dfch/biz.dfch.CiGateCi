---
classification: null
created: '2026-12-29T09:30:52.033+01:00'
id: 0fdf1d83-72af-4a35-a1a9-119f3cb46c95
status: draft
type: txt
updated: '2026-12-29T10:45:56.548+01:00'
version: 1.0.0
---

# Recipe mutation-java

Purpose: the mutation tests of the java project with PIT (feat-6-gate-improvement-1-2-0,
task 150.130; REQ-008; the SpecMgrDemo model, packs/java/README.md). An OPT-IN recipe with
a NIGHTLY OR MANUAL cadence - NOT a per-PR gate (the plan pins the cadence, REQ-008; the
standard ships the recipe and a consuming repository wires the cadence into its own CI -
this repository carries no java project, the recipe passes here vacuously). The recipe
detects the java project at the root of the repository (the dead-code detection markers):
pom.xml -> the Maven anchor; build.gradle or build.gradle.kts -> a Gradle marker. A
repository without a marker has no java project; the recipe passes with an informational
line (the dead-code "no language" pattern).

The toolchain of the java pack is the Maven Wrapper (`./mvnw` pins Maven; the pack
documents it); a Gradle marker without a pom.xml stops the recipe (exit 2). One run of
`./mvnw` starts the PIT goal (PIT_VERSION of tools/versions.env, the pinning rule of the
java-pack Maven plugins - the CYCLONEDX_MAVEN_PLUGIN_VERSION pattern; the SpecMgrDemo
mutation-backend model): the phase test-compile, then
`org.pitest:pitest-maven:<version>:mutationCoverage`. PIT mutates the compiled classes of
the module and runs the target tests of the pom on each mutant. The run must be green: a
red run stops the recipe (exit 1). It makes the report (the deliverable):
target/pit-reports/ (index.html and mutations.xml - the PIT defaults; the consuming
repository keeps the folder out of git, through target/) and prints the mutation counts of
the XML report. A project without test source roots is skipped by PIT: the run is green
without a report, and the recipe prints an informational line (the report cadence needs the
tests of the module; packs/java/README.md documents the pom wiring).

## Command

```text
just mutation-java
```

The recipe starts the script `tools/gates/mutation_java.py` with `uv run --frozen
python`.

## Parameters

None through the recipe. The script accepts `--root DIR` (the tests use fixture trees and
runtime-built scratch repos).

## Exit codes

The house contract 0/1/2.

- 0: the PIT run is green (or the repository has no java project - the recipe passes
  vacuously with an informational line). A green run without a report is a pass, not an
  error: a project without test source roots is skipped by PIT, and the recipe prints an
  informational line (decision D31, review fix E3 - the report cadence needs the tests of
  the module; packs/java/README.md documents the pom wiring).
- 1: a finding - the PIT run is red (the target tests fail without mutation).
- 2: an operational error - no Maven Wrapper, a Gradle-only repository, the run failed to
  run (dependency resolution, a plugin execution error such as the test-library plugin not
  being wired, a wrapper failure - the classification of decision D31), the PIT report
  cannot be read.

## Findings and fix

A surviving mutant: strengthen the tests (the report names the mutant and the module). A
red run: fix the run error. The mutation score is a measure of the test suite, not a gate
of the pull request; the cadence is nightly or manual.

## CI job mapping

NO CI job of its own - an opt-in recipe on a nightly or manual cadence, NOT a per-PR gate
(the plan pins the cadence, REQ-008; the adoption is per consuming repository, which wires
the schedule or the manual run into its own CI).

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Updates

<!-- Newest entry first -- prepend new entries directly below this comment. -->

### 2026-12-29 09:44:31.185+00:00 - The exit contract of the green run without a report

The exit section aligned the doc and the code (feat-6 review fix round, findings E3/B1): a
green PIT run without a report is a pass with an informational line (a project without test
source roots is skipped by PIT - the implemented contract, decision D31), and an
operational failure to run (dependency resolution, a plugin execution error, a wrapper
failure - the classification of decision D31) is exit 2, not a finding.

### 2026-12-29 08:29:54.927+00:00 - Created

The recipe TXT of the `mutation-java` recipe (feat-6, REQ-008): purpose, command, parameters, exit codes, finding interpretation and fix, CI job mapping.
