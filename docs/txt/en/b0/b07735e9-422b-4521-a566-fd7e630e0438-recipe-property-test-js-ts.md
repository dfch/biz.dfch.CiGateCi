---
classification: null
created: '2026-12-29T09:30:51.963+01:00'
id: b07735e9-422b-4521-a566-fd7e630e0438
status: draft
type: txt
updated: '2026-12-29T09:30:51.963+01:00'
version: 1.0.0
---

# Recipe property-test-js-ts

Purpose: the property tests of the js-ts project with fast-check (feat-6-gate-improvement-1-2-0,
task 150.110; REQ-008; the SpecMgrDemo model, packs/js-ts/README.md). An OPT-IN recipe, not
a per-PR gate: the plan calls the property tests recipes; a consuming repository that
adopts them runs them on the cadence it picks (the nightly or manual cadence of the
mutation recipes is the model). The recipe detects the js-ts project at the root of the
repository (the dead-code detection marker): package.json. A repository without the marker
has no js-ts project; the recipe passes with an informational line (the dead-code "no
language" pattern) - this repository is python-only, the recipe passes here vacuously.

The toolchain of the js-ts pack is pnpm (the pack documents it): the locked install
(`pnpm install --frozen-lockfile --ignore-scripts`; the pnpm-lock.yaml is committed - the
"locked restore" of the GraphMgr model). The recipe verifies first that the package carries
fast-check (the property-test tool of the js-ts pack) and that the repository wires its
property tests into the `test:property` script (the trio precedent: the repository wires
its own wiring - like the format:check and build scripts; a missing tooling pin is an
operational error with guidance, never a silent pass). It runs the property tests:
`pnpm run test:property` (the Vitest run of the property-test files, with fast-check as
the property library - the SpecMgrDemo model runs the property tests through Vitest).

## Command

```text
just property-test-js-ts
```

The recipe starts the script `tools/gates/property_test_js_ts.py` with `uv run --frozen
python`.

## Parameters

None through the recipe. The script accepts `--root DIR` (the tests use fixture trees and
runtime-built scratch repos with a fake pnpm - the phase-140 pattern).

## Exit codes

The house contract 0/1/2.

- 0: the property tests pass (or the repository has no js-ts project - the recipe passes
  vacuously with an informational line).
- 1: a finding - a property test fails.
- 2: an operational error - pnpm missing, no lock file, the wiring missing, a failed
  install.

## Findings and fix

A failing property test: fix the code or the property (the falsified sample names the
input). A repository without a js-ts project passes vacuously - the recipe is for a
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

### 2026-12-29 08:29:54.927+00:00 - Created

The recipe TXT of the `property-test-js-ts` recipe (feat-6, REQ-008): purpose, command, parameters, exit codes, finding interpretation and fix, CI job mapping.
