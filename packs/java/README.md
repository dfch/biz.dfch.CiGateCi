# Java gate pack

Gates for a Java repository (Maven). Part of the CI gate standard
(biz.dfch.CiGateCi); the core gates stay, this pack adds the Java ones.

## Tools and pins

| Tool | Pin | Source |
|---|---|---|
| JDK (Temurin) | 21.0.13+9 | consumer-side pin (the setup action of the consuming repository, e.g. `actions/setup-java` with temurin; the pack documents the version) |
| Maven | 3.10.0 (the wrapper pins it) | the Maven Wrapper (`.mvn/wrapper/maven-wrapper.properties`; `./mvnw` pins it) |
| JUnit | 5.14.4 | the pom (consumer-side pin) |
| Testcontainers | 1.21.4 | the pom (consumer-side pin) |
| jqwik | 1.10.2 | the pom (consumer-side pin; the property-test recipe verifies the wiring) |
| PIT (mutation) | 1.30.2 | `PIT_VERSION` (a standard pin of tools/versions.env; the mutation recipe runs the goal with the pin; the pom wires the JUnit 5 support of PIT) |
| ArchUnit | 1.5.1 | the pom (consumer-side pin) |
| JaCoCo | 0.8.16 | `JACOCO_VERSION` (a standard pin of tools/versions.env; the coverage gate runs the goals with the pin) |
| cyclonedx-maven-plugin | 2.9.3 | `CYCLONEDX_MAVEN_PLUGIN_VERSION` (a standard pin of tools/versions.env) |
| PMD | 7.31.0 | `PMD_VERSION` + `PMD_SHA256` (standard pins of tools/versions.env; checksummed download; the dead-code gate) |

The Maven Wrapper (`./mvnw`) pins Maven; the JDK is a consumer-side pin (the setup action
of the consuming repository, e.g. `actions/setup-java`); the test tools are consumer-side
pins (the pom). `check-pins` never reads the pom: it checks the keys of the standard's
`tools/versions.env` - the tool set of the standard (the java-pack keys it carries:
PIT_VERSION, JACOCO_VERSION, CYCLONEDX_MAVEN_PLUGIN_VERSION, PMD_VERSION, PMD_SHA256;
the full list is the file).

## Gates

```just
# Gate: the unit tests pass (JUnit, with jqwik and ArchUnit on the classpath).
test-unit:
    @./mvnw test

# Gate: the integration tests pass (Testcontainers, one container).
test-integration:
    @./mvnw verify

# Test: the mutation score (PIT) - a report; the threshold is set from the baseline.
mutation:
    @./mvnw org.pitest:pitest-maven:mutationCoverage

# Report: the coverage (JaCoCo) - a report, no threshold.
coverage:
    @./mvnw org.jacoco:jacoco-maven-plugin:prepare-agent test org.jacoco:jacoco-maven-plugin:report
```

## Supply chain: SBOM generation (feat-6, phase 120)

The standard `sbom` recipe (tools/gates/sbom.py) makes the SBOM of the java pack: it
detects `pom.xml` at the root, runs the Maven Wrapper with the pinned
cyclonedx-maven-plugin (`CYCLONEDX_MAVEN_PLUGIN_VERSION` of tools/versions.env, the
goal `makeAggregateBom`) and copies the result to `build/sbom/java.cdx.json`. The
wrapper pins Maven; the script never uses the Maven of the machine.

```just
# Make the SBOM files (CycloneDX) into build/sbom/ (the java pack via the
# cyclonedx-maven-plugin). Not a gate: the builder of the two gates below.
sbom:
    @uv run --frozen python tools/gates/sbom.py

# Gate: the known vulnerabilities (OSV-Scanner over the SBOM; opt-in per D20).
vuln-scan: sbom
    @uv run --frozen python tools/gates/vuln_scan.py

# Gate: the SBOM licences against the permitted-licences list (opt-in per D20).
license-check: sbom
    @uv run --frozen python tools/gates/license_check.py
```

The SBOM feeds the two opt-in supply-chain gates (vuln-scan, license-check); a
consuming repository enables them in its own justfile and CI (recipe-only adoption,
the mandatory set stays offline and universal).

## Dead code: the dead-code gate (feat-6, phase 130)

The standard `dead-code` recipe (tools/gates/dead_code.py) is the dead-code gate of
the java pack: it detects `pom.xml`, `build.gradle` or `build.gradle.kts` at the root
and runs PMD (pinned as `PMD_VERSION` of tools/versions.env - the pinning rule: a
checksummed download; the OSV-Scanner pattern of phase 120: `PMD_SHA256` is the sha256
of the release archive `pmd-dist-<version>-bin.zip`; the gate downloads it, verifies
the checksum and caches it in `build/tools/pmd-<version>/`). PMD runs on the JVM of
the machine or of the runner. The gate is blocking by default: exit 1 on any finding,
no WARN mode.

The gate generates the unusedcode ruleset (PMD 7 has no single unusedcode ruleset):
the `Unused*` rules of the bestpractices and errorprone categories (UnusedAssignment,
UnusedFormalParameter, UnusedLabel, UnusedLocalVariable, UnusedPrivateField,
UnusedPrivateMethod, UnusedNullCheckInEquals, UnusedReturnValue) and runs
`pmd check` over the repository.

A finding is removed only through explicit configuration: the PMD suppressions -
`@SuppressWarnings("PMD.<RuleName>")` on the declaration (and the `// NOPMD` comment
where an annotation does not fit).

```just
# Gate: the dead code of the repository, per language pack (java: PMD).
dead-code:
    @uv run --frozen python tools/gates/dead_code.py
```

One CI job (job id `dead-code`).

## Build, format and test: the per-pack gates (feat-6, phase 140)

The standard carries the java trio of the GraphMgr model (REQ-007, decision D25):

```just
# Gate: the Java code follows the formatter the pom wires in.
format-java:
    @uv run --frozen python tools/gates/format_java.py

# Gate: the java project builds with the Maven Wrapper.
build-java:
    @uv run --frozen python tools/gates/build_java.py

# Gate: the unit tests of the java project pass.
test-java:
    @uv run --frozen python tools/gates/test_java.py
```

One CI job per recipe (the job ids `format-java`, `build-java`, `test-java`).

Detection: the gates find the java project at the root of the repository - `pom.xml` is
the Maven anchor; a Gradle marker (`build.gradle`, `build.gradle.kts`) without a
`pom.xml` stops the gate (exit 2): this pack documents the Maven Wrapper as its
toolchain, and the gate never runs an invocation it does not document (a Gradle
repository adapts the recipes to its wrapper). A repository without a marker passes the
gate with an informational line (the dead-code "no language" pattern).

The toolchain is the Maven Wrapper: `./mvnw` is committed (the wrapper pins Maven; the
Adoption section adds it). The invocations:

* `format-java`: `./mvnw --batch-mode --no-transfer-progress spotless:check`. The pom
  wires the formatter - the reference is `com.diffplug.spotless:spotless-maven-plugin`
  (e.g. with `googleJavaFormat`); a pom without the plugin stops the gate (exit 2, the
  roe-manifest precedent: a missing tooling pin is an operational error with guidance).
  A finding means the formatter would change something (run `./mvnw spotless:apply` and
  commit).
* `build-java`: `./mvnw --batch-mode --no-transfer-progress -DskipTests
  -Dmaven.compiler.showWarnings=true -Dmaven.compiler.failOnWarning=true package` - the
  package phase, the tests belong to test-java, compiler warnings as errors (the
  "warnings as errors" of the GraphMgr model).
* `test-java`: `./mvnw --batch-mode --no-transfer-progress test` (the test-unit recipe
  of this pack; the JUnit Platform runs the JUnit and jqwik tests of the pom).

The exit codes are the house contract: 0 pass, 1 a finding, 2 an operational error (no
Maven Wrapper, the Gradle-only stop, the formatter not wired in).

## Optional Tier 2: coverage, property tests, mutation tests (feat-6, phase 150)

The standard carries the java Tier 2 recipes (REQ-008; decision D26). They are OPT-IN
("adopted per consuming repository"); this repository carries no java project, the
recipes pass here vacuously (the dead-code "no language" pattern).

```just
# Gate: the coverage report of the java pack with JaCoCo, report-first.
coverage-java:
    @uv run --frozen python tools/gates/coverage_java.py

# Recipe: the property tests of the java project with jqwik (nightly or manual cadence).
property-test-java:
    @uv run --frozen python tools/gates/property_test_java.py

# Recipe: the mutation tests of the java project with PIT (nightly or manual cadence).
mutation-java:
    @uv run --frozen python tools/gates/mutation_java.py
```

* `coverage-java` is a per-PR gate (one CI job, job id `coverage-java`): one run of the
  Maven Wrapper starts the JaCoCo goals of `JACOCO_VERSION` (prepare-agent, the phase
  test, report - the SpecMgrDemo coverage-backend model); the report is the deliverable
  (`target/site/jacoco/`, keep it out of git through `target/`). REPORT-FIRST: no
  threshold at adoption; a consuming repository sets the threshold from its measured
  baseline: one line `java <percent>` in `tools/coverage/thresholds.txt`.
* `property-test-java` runs `./mvnw test -Dtest=*PropertyTest` (the SpecMgrDemo
  convention: the property-test classes carry the PropertyTest suffix). The pom must
  wire jqwik (a missing wiring is an operational error, the roe-manifest precedent).
* `mutation-java` starts `org.pitest:pitest-maven:<PIT_VERSION>:mutationCoverage` after
  the phase test-compile (the SpecMgrDemo mutation-backend model); the report is
  `target/pit-reports/`. The pom wires the JUnit 5 support of PIT
  (org.pitest:pitest-junit5-plugin, as the tools table above says); the goal's version
  comes from `PIT_VERSION` on the command line - the pom does not wire the PIT plugin for
  the goal itself (the CYCLONEDX_MAVEN_PLUGIN_VERSION pattern, decision D26(c)), and
  naming the target classes and tests is not required (PIT defaults them to the test
  build directory).
* Cadence: coverage runs per pull request; the property and mutation recipes run on a
  nightly or manual cadence - NOT a per-PR gate (the plan pins the cadence; the
  standard ships no CI job for them, the adoption and the cadence are per consuming
  repository).

The exit codes are the house contract: 0 pass, 1 a finding (the run is red or the
coverage is below the threshold), 2 an operational error - per gate: no Maven Wrapper,
the Gradle-only stop, jqwik not wired in (property-test-java), a failed run that carries
no violation of the check (the classification of decision D31); `coverage-java` stops
with 2 when the report is not made (the JaCoCo run was green but `target/site/jacoco/`
lacks jacoco.xml or index.html); `mutation-java` passes with an informational line when a
green run made no report (a project without test source roots is skipped by PIT - the
implemented contract, decisions D31(g)/E3); `property-test-java` has no report concept.

## Adoption

1. Add the Maven Wrapper (`./mvnw`) and the pom with the pinned test tools.
2. Copy the recipes into the justfile; add a CI job per recipe; the setup action
   installs the JDK (`actions/setup-java`, temurin).
3. `check-pins` checks the standard's keys of `tools/versions.env` (the pins the
   standard's own tool set carries - PIT_VERSION, JACOCO_VERSION,
   CYCLONEDX_MAVEN_PLUGIN_VERSION, PMD_VERSION/PMD_SHA256 and the pins of the other
   gates); it never reads the pom: the pom versions are consumer-side pins (step 1).

## Reference

SpecMgrDemo feat-7-verification-architecture-tools (test, mutation, coverage,
architecture).
