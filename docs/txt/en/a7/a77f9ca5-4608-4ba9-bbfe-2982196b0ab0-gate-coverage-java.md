---
classification: null
created: '2026-12-29T09:30:42.615+01:00'
id: a77f9ca5-4608-4ba9-bbfe-2982196b0ab0
status: draft
type: txt
updated: '2026-12-29T10:46:06.432+01:00'
version: 1.0.0
---

# Gate coverage-java

Purpose: the coverage report of the java pack with JaCoCo, REPORT-FIRST (feat-6-gate-
improvement-1-2-0, task 150.100; REQ-008; the SpecMgrDemo report-first model,
packs/java/README.md). The gate detects the java project at the root of the repository (the
dead-code detection markers): pom.xml -> the Maven anchor; build.gradle or build.gradle.kts
-> a Gradle marker. A repository without a marker has no java project; the gate passes with
an informational line (the dead-code "no language" pattern). The toolchain of the java pack
is the Maven Wrapper (`./mvnw` pins Maven; the pack documents it); a Gradle marker without
a pom.xml stops the gate (exit 2), like the java trio.

One run of `./mvnw` starts the JaCoCo goals (JACOCO_VERSION of tools/versions.env, the
pinning rule of the java-pack Maven plugins - the CYCLONEDX_MAVEN_PLUGIN_VERSION pattern;
the SpecMgrDemo coverage-backend model): prepare-agent, the phase test (the unit tests of
the project), report. The run must be green: a red suite stops the gate (exit 1). It makes
the report (the deliverable): target/site/jacoco/ (index.html and jacoco.xml - the
consuming repository keeps the folder out of git, through target/) and prints the LINE and
BRANCH numbers of the report element.

REPORT-FIRST (the plan, REQ-008): no threshold at adoption. A consuming repository sets
the threshold from its measured baseline: one line `java <percent>` in
tools/coverage/thresholds.txt; with a threshold the gate fails (exit 1) when the measured
line coverage is below it. Without a line the gate makes the report and passes.

## Command

```text
just coverage-java
```

The recipe starts the gate script `tools/gates/coverage_java.py` with `uv run --frozen
python`.

## Parameters

None through the recipe. The script accepts `--root DIR` (the tests use fixture trees and
runtime-built scratch repos).

## Exit codes

The house contract 0/1/2.

- 0: the report is made (the run is green; the threshold is met or no threshold is set -
  report-first at adoption).
- 1: a finding - the suite is red (a compile or a test failure) or the coverage is below
  the configured threshold.
- 2: an operational error - no Maven Wrapper, a Gradle-only repository, the run failed to
  run (dependency resolution, a JaCoCo agent or plugin execution error, a wrapper failure -
  the classification of decision D31), the report not made, a wrong thresholds file.

## Findings and fix

A red run: fix the failing tests. A coverage below the threshold: raise the coverage or
lower the threshold line in tools/coverage/thresholds.txt (an owner decision, set from the
measured baseline). Without a threshold line the gate only reports.

## CI job mapping

The CI job `coverage-java` runs `just coverage-java` with a 15-minute timeout; the job id
is the recipe name. The job belongs to ci.yml; it passes vacuously in a repository without
a java project.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Updates

<!-- Newest entry first -- prepend new entries directly below this comment. -->

### 2026-12-29 09:44:31.185+00:00 - The classification of the Maven run

The exit section aligned the doc and the code (feat-6 review fix round, finding B1): a red
suite (a compile or a test failure) is a finding (exit 1); an operational failure to run
(dependency resolution, a JaCoCo agent or plugin execution error, a wrapper failure - the
classification of decision D31) is exit 2.

### 2026-12-29 08:29:54.927+00:00 - Created

The recipe TXT of the `coverage-java` gate (feat-6, REQ-008): purpose, command, parameters, exit codes, finding interpretation and fix, CI job mapping.
