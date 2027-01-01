---
classification: null
created: '2026-12-29T09:30:31.568+01:00'
id: 16d73839-a769-4e24-aa9e-7d6da0dd5e41
status: draft
type: txt
updated: '2026-12-29T09:30:31.568+01:00'
version: 1.0.0
---

# Gate format-java

Purpose: the Java code follows the formatter the pom wires in (feat-6-gate-improvement-1-2-0,
task 140.120; REQ-007; the GraphMgr dotnet trio as the model, packs/java/README.md). The
gate detects the java project at the root of the repository (the dead-code detection
markers): pom.xml -> the Maven anchor; build.gradle or build.gradle.kts -> a Gradle marker.
A repository without a marker has no java project; the gate passes with an informational
line (the dead-code "no language" pattern).

The toolchain of the java pack is the Maven Wrapper (`./mvnw` pins Maven; the pack
documents it). A Gradle marker without a pom.xml stops the gate (exit 2): the pack documents
the Maven Wrapper, and the gate never runs an invocation it does not document - a Gradle
repository adapts the recipe (packs/java/README.md).

The format check runs the Spotless check (`./mvnw --batch-mode --no-transfer-progress
spotless:check`); the gate verifies first that the pom references
com.diffplug.spotless:spotless-maven-plugin (the roe-manifest precedent: a missing tooling
pin is an operational error with guidance, never a silent pass). The gate never changes a
file: it fails (exit 1) when the formatter would change something.

## Command

```text
just format-java
```

The recipe starts the gate script `tools/gates/format_java.py` with `uv run --frozen
python`.

## Parameters

None through the recipe. The script accepts `--root DIR` (the tests use fixture trees and
runtime-built scratch repos).

## Exit codes

The house contract 0/1/2.

- 0: the code follows the formatter (or the repository has no java project - the gate
  passes vacuously with an informational line).
- 1: a finding - the formatter would change something.
- 2: an operational error - a Gradle-only repository, no Maven Wrapper, the formatter not
  wired in, the check failed to run.

## Findings and fix

Run `./mvnw spotless:apply` to apply the formatter, review and commit the changes. A
repository without a java project passes vacuously - the gate is for a consuming repository
that carries one.

## CI job mapping

The CI job `format-java` runs `just format-java` with a 15-minute timeout; the job id is
the recipe name. The job belongs to ci.yml; it passes vacuously in a repository without a
java project.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Updates

<!-- Newest entry first -- prepend new entries directly below this comment. -->

### 2026-12-29 08:29:54.927+00:00 - Created

The recipe TXT of the `format-java` gate (feat-6, REQ-007): purpose, command, parameters, exit codes, finding interpretation and fix, CI job mapping.
