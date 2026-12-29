# Java gate pack

Gates for a Java repository (Maven). Part of the CI gate standard
(biz.dfch.CiGateCi); the core gates stay, this pack adds the Java ones.

## Tools and pins

| Tool | Pin | Source |
|---|---|---|
| JDK (Temurin) | 21.0.13+9 | `JDK_VERSION` + checksum |
| Maven | 3.10.0 (the wrapper pins it) | `MAVEN_VERSION` + checksum |
| JUnit | 5.14.4 | `JUNIT_VERSION`, the pom |
| Testcontainers | 1.21.4 | `TESTCONTAINERS_VERSION`, the pom |
| jqwik | 1.10.2 | `JQWIK_VERSION`, the pom |
| PIT (mutation) | 1.30.2 | `PIT_VERSION`, the pom |
| ArchUnit | 1.5.1 | `ARCHUNIT_VERSION`, the pom |
| JaCoCo | 0.8.16 | `JACOCO_VERSION`, the pom |
| cyclonedx-maven-plugin | 2.9.3 | `CYCLONEDX_MAVEN_PLUGIN_VERSION` |

The Maven Wrapper (`./mvnw`) pins Maven; the JDK and the test tools are pinned
in the pom and compared by `check-pins`.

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

## Adoption

1. Add the Maven Wrapper (`./mvnw`) and the pom with the pinned test tools.
2. Copy the recipes into the justfile; add a CI job per recipe; the setup action
   installs the JDK (`actions/setup-java`, temurin).
3. `check-pins` compares the pom versions with `tools/versions.env`.

## Reference

SpecMgrDemo feat-7-verification-architecture-tools (test, mutation, coverage,
architecture).
