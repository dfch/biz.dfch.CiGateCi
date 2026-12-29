---
classification: null
created: '2026-12-29T09:30:51.899+01:00'
id: 423e762d-262e-420e-ad1b-7b7979874041
status: draft
type: txt
updated: '2026-12-29T10:46:06.716+01:00'
version: 1.0.0
---

# Recipe property-test-java

Purpose: the property tests of the java project with jqwik (feat-6-gate-improvement-1-2-0,
task 150.110; REQ-008; the SpecMgrDemo model, packs/java/README.md). An OPT-IN recipe, not
a per-PR gate: the plan calls the property tests recipes; a consuming repository that
adopts them runs them on the cadence it picks (the nightly or manual cadence of the
mutation recipes is the model). The recipe detects the java project at the root of the
repository (the dead-code detection markers): pom.xml -> the Maven anchor; build.gradle or
build.gradle.kts -> a Gradle marker. A repository without a marker has no java project; the
recipe passes with an informational line (the dead-code "no language" pattern) - this
repository carries no java project, the recipe passes here vacuously.

The toolchain of the java pack is the Maven Wrapper (`./mvnw` pins Maven; the pack
documents it); a Gradle marker without a pom.xml stops the recipe (exit 2). The recipe
verifies first that the pom carries jqwik (the property-test tool of the java pack; the
roe-manifest precedent: a missing tooling pin is an operational error with guidance, never
a silent pass). It runs the property tests: `./mvnw --batch-mode --no-transfer-progress
test -Dtest=*PropertyTest` (the SpecMgrDemo convention: the property-test classes carry
the PropertyTest suffix, and surefire runs the named pattern; the jqwik engine of the JUnit
Platform runs them).

## Command

```text
just property-test-java
```

The recipe starts the script `tools/gates/property_test_java.py` with `uv run --frozen
python`.

## Parameters

None through the recipe. The script accepts `--root DIR` (the tests use fixture trees and
runtime-built scratch repos).

## Exit codes

The house contract 0/1/2.

- 0: the property tests pass (or the repository has no java project - the recipe passes
  vacuously with an informational line).
- 1: a finding - a property test fails or the run does not find the property tests.
- 2: an operational error - no Maven Wrapper, a Gradle-only repository, jqwik not wired
  in, the run failed to run (dependency resolution, a plugin execution error, a wrapper
  failure - the classification of decision D31).

## Findings and fix

A failing property test: fix the code or the property (the falsified sample names the
input). A run that finds no property tests: check the PropertyTest naming convention of the
classes. A repository without a java project passes vacuously - the recipe is for a
consuming repository that carries one.

## CI job mapping

NO CI job of its own - an opt-in recipe on a nightly or manual cadence, not a per-PR gate
(the plan pins the cadence, REQ-008; the adoption is per consuming repository, which wires
the schedule or the manual run into its own CI).

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Updates

<!-- Newest entry first -- prepend new entries directly below this comment. -->

### 2026-12-29 09:44:31.185+00:00 - The classification of the Maven run

The exit section aligned the doc and the code (feat-6 review fix round, finding B1): a
failing property test or a run without property tests is a finding (exit 1); an operational
failure to run (dependency resolution, a plugin execution error, a wrapper failure - the
classification of decision D31) is exit 2.

### 2026-12-29 08:29:54.927+00:00 - Created

The recipe TXT of the `property-test-java` recipe (feat-6, REQ-008): purpose, command, parameters, exit codes, finding interpretation and fix, CI job mapping.
