# JS / TS gate pack

Gates for a JavaScript / TypeScript repository (pnpm). Part of the CI gate
standard (biz.dfch.CiGateCi); the core gates stay, this pack adds the JS/TS ones.

## Tools and pins

| Tool | Pin | Source |
|---|---|---|
| Node | 26.13.0 | consumer-side pin (the consuming repository; the setup action installs it, the pack documents the version) |
| pnpm | 12.16.1 | consumer-side pin (the consuming repository; the packageManager field / the setup action, the pack documents the version) |
| TypeScript | 5.9.3 | consumer-side pin (package.json + pnpm-lock.yaml) |
| Vitest | the version the repository pins | consumer-side pin via package.json + pnpm-lock.yaml (decision D26(c); the test and the coverage gates run it) |
| @vitest/coverage-v8 | the line of Vitest | the coverage gate verifies the wiring (Vitest v8 provider) |
| Playwright | 1.65.0 | consumer-side pin (package.json + pnpm-lock.yaml; the repository wires its e2e tests) |
| Stryker (mutation) | 10.1.1 | consumer-side pin via package.json + pnpm-lock.yaml (the mutation recipe verifies the wiring; the repository wires stryker.config.json) |
| fast-check (property) | the version the repository pins | the property-test recipe verifies the wiring (package.json + pnpm-lock.yaml) |
| cdxgen | 12.9.3 | `CDXGEN_VERSION` (a standard pin of tools/versions.env; npm package version) |
| knip | 6.59.0 | `KNIP_VERSION` (a standard pin of tools/versions.env; npm package version; the dead-code gate) |

Exact versions (no ranges) in `package.json`, each with its registry integrity in
`pnpm-lock.yaml` - the consumer-side pins of the repository. `check-pins` does NOT read
them: it checks the keys of the standard's `tools/versions.env` (the js-ts keys it
carries: CDXGEN_VERSION, KNIP_VERSION; the full list is the file).

## Gates

```just
# Frozen install from the lock file.
install:
    @pnpm install --frozen-lockfile --ignore-scripts

# Gate: the types check.
typecheck:
    @pnpm tsc --noEmit --strict

# Test: the unit tests.
test-unit:
    @pnpm vitest run
```

## Supply chain: SBOM generation (feat-6, phase 120)

The standard `sbom` recipe (tools/gates/sbom.py) makes the SBOM of the js-ts pack: it
detects `package.json` at the root and runs cdxgen (the npm package
`@cyclonedx/cdxgen`, pinned as `CDXGEN_VERSION` of tools/versions.env - the pinning
rule: a pinned npm package version; the builder installs it into `build/tools/cdxgen`
with npm) with `--type js` and the license-compliance profile. The result is
`build/sbom/js-ts.cdx.json`. Run it with `pnpm-lock.yaml` present: cdxgen reads the
lock file and makes the SBOM of the locked tree (no installation happens; the builder
passes `--no-install-deps`).

```just
# Make the SBOM files (CycloneDX) into build/sbom/ (the js-ts pack via cdxgen).
# Not a gate: the builder of the two gates below.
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
the js-ts pack: it detects `package.json` at the root and runs knip (pinned as
`KNIP_VERSION` of tools/versions.env - the pinning rule: a pinned npm package version,
the cdxgen pattern of phase 120: the gate installs the `knip` npm package into
`build/tools/knip` with npm). The gate is blocking by default: exit 1 on any finding,
no WARN mode.

A finding is removed only through explicit configuration: the `knip.json` config at
the root - the `ignore` globs (and the other knip config fields: `entry`, `project`,
`ignoreDependencies`, ...).

```just
# Gate: the dead code of the repository, per language pack (js-ts: knip).
dead-code:
    @uv run --frozen python tools/gates/dead_code.py
```

One CI job (job id `dead-code`).

## Build, format and test: the per-pack gates (feat-6, phase 140)

The standard carries the js-ts trio of the GraphMgr model (REQ-007, decision D25):

```just
# Gate: the js-ts code follows the format check of the project.
format-js-ts:
    @uv run --frozen python tools/gates/format_js_ts.py

# Gate: the js-ts project builds.
build-js-ts:
    @uv run --frozen python tools/gates/build_js_ts.py

# Gate: the unit tests of the js-ts project pass.
test-js-ts:
    @uv run --frozen python tools/gates/test_js_ts.py
```

One CI job per recipe (the job ids `format-js-ts`, `build-js-ts`, `test-js-ts`).

Detection: the gates find the js-ts project at the root of the repository -
`package.json`, the dead-code detection marker. A repository without the marker passes
the gate with an informational line (the dead-code "no language" pattern).

The toolchain is pnpm (this pack documents it): the gates make the locked install
`pnpm install --frozen-lockfile --ignore-scripts` (the install recipe of this pack;
`pnpm-lock.yaml` is committed - the "locked restore" of the GraphMgr model) and then
run the project wiring:

* `format-js-ts`: `pnpm run format:check` - the repository wires its formatter (e.g.
  prettier) into the `format:check` script; a package.json without the script stops the
  gate (exit 2, the roe-manifest precedent). A finding means the formatter would change
  something (run the apply command and commit).
* `build-js-ts`: `pnpm run build` - the build script of package.json (the SpecMgrDemo
  model: tsc and the bundler live in it).
* `test-js-ts`: `pnpm exec vitest run` - the test-unit recipe of this pack; the package
  must carry vitest (the test runner of the pack - a consumer-side pin via package.json +
  pnpm-lock.yaml, decision D26(c); tools/versions.env carries no `VITEST_VERSION` key); a
  package.json without vitest stops the gate (exit 2).

The exit codes are the house contract: 0 pass, 1 a finding, 2 an operational error
(pnpm missing, no lock file, the wiring missing, a failed install).

## Optional Tier 2: coverage, property tests, mutation tests (feat-6, phase 150)

The standard carries the js-ts Tier 2 recipes (REQ-008; decision D26). They are OPT-IN
("adopted per consuming repository"); this repository is python-only, the recipes pass
here vacuously (the dead-code "no language" pattern).

```just
# Gate: the coverage report of the js-ts pack with the Vitest v8 provider, report-first.
coverage-js-ts:
    @uv run --frozen python tools/gates/coverage_js_ts.py

# Recipe: the property tests of the js-ts project with fast-check (nightly or manual cadence).
property-test-js-ts:
    @uv run --frozen python tools/gates/property_test_js_ts.py

# Recipe: the mutation tests of the js-ts project with Stryker (nightly or manual cadence).
mutation-js-ts:
    @uv run --frozen python tools/gates/mutation_js_ts.py
```

* `coverage-js-ts` is a per-PR gate (one CI job, job id `coverage-js-ts`): the locked
  install, then `pnpm exec vitest run --coverage` with the v8 provider (the package
  must carry vitest and `@vitest/coverage-v8` at the versions it pins - a missing
  wiring is an operational error, the roe-manifest precedent). The report is the
  deliverable (`coverage/`: index.html and coverage-summary.json, keep it out of git).
  REPORT-FIRST: no threshold at adoption; a consuming repository sets the threshold
  from its measured baseline: one line `js-ts <percent>` in
  `tools/coverage/thresholds.txt`.
* `property-test-js-ts` runs the `test:property` script of package.json (the
  repository wires the Vitest run of its property-test files into it; fast-check is
  the property library - the SpecMgrDemo model runs the property tests through
  Vitest). A missing fast-check dependency or a missing script is an operational error.
* `mutation-js-ts` runs `pnpm exec stryker run` (the package must carry
  `@stryker-mutator/core` and the repository wires `stryker.config.json`: the mutated
  scope, the test runner and the report files - the SpecMgrDemo model). The mutation
  score is a measure of the test suite, not a gate of the pull request.
* Cadence: coverage runs per pull request; the property and mutation recipes run on a
  nightly or manual cadence - NOT a per-PR gate (the plan pins the cadence; the
  standard ships no CI job for them, the adoption and the cadence are per consuming
  repository).

The exit codes are the house contract: 0 pass, 1 a finding (the run is red or the
coverage is below the threshold), 2 an operational error (pnpm missing, no lock file,
the wiring missing, a failed install) - per gate: `coverage-js-ts` stops with 2 when the
report is not made (the Vitest run was green but `coverage/` lacks index.html or
coverage-summary.json); `mutation-js-ts` does NOT verify a report after a green run (the
report is made as the stryker.config.json configures it); `property-test-js-ts` has no
report concept.

## Adoption

1. Add `package.json` (exact versions) and `pnpm-lock.yaml`; the setup action
   installs Node and pnpm.
2. Copy the recipes into the justfile; add a CI job per recipe.
3. `check-pins` checks the standard's keys of `tools/versions.env` (CDXGEN_VERSION,
   KNIP_VERSION - the pins the standard's own tools run); `package.json` and the lock
   file are consumer-side pins (step 1) - `check-pins` does not read them.

## Reference

SpecMgrDemo feat-7-verification-architecture-tools (typecheck, test-unit,
test-e2e, mutation).
