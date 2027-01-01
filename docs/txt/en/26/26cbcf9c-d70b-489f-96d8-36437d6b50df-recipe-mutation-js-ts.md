---
classification: null
created: '2026-12-29T09:30:52.096+01:00'
id: 26cbcf9c-d70b-489f-96d8-36437d6b50df
status: draft
type: txt
updated: '2026-12-29T09:30:52.096+01:00'
version: 1.0.0
---

# Recipe mutation-js-ts

Purpose: the mutation tests of the js-ts project with Stryker (feat-6-gate-improvement-1-2-0,
task 150.130; REQ-008; the SpecMgrDemo model, packs/js-ts/README.md). An OPT-IN recipe with
a NIGHTLY OR MANUAL cadence - NOT a per-PR gate (the plan pins the cadence, REQ-008; the
standard ships the recipe and a consuming repository wires the cadence into its own CI -
this repository is python-only, the recipe passes here vacuously). The recipe detects the
js-ts project at the root of the repository (the dead-code detection marker): package.json.
A repository without the marker has no js-ts project; the recipe passes with an
informational line (the dead-code "no language" pattern).

The toolchain of the js-ts pack is pnpm (the pack documents it): the locked install
(`pnpm install --frozen-lockfile --ignore-scripts`; the pnpm-lock.yaml is committed - the
"locked restore" of the GraphMgr model). The recipe verifies first that the package carries
Stryker (@stryker-mutator/core - the tool of the js-ts pack; the versions are the ones of
the repository - the js-ts pack pins its npm packages in package.json and pnpm-lock.yaml)
and that the repository wires the mutation run into stryker.config.json (the config carries
the mutated scope, the test runner and the report files - the SpecMgrDemo model; a missing
tooling pin is an operational error with guidance, never a silent pass). It runs the
mutation tests: `pnpm exec stryker run` (the config makes the report - the SpecMgrDemo
model writes it into mutation-report/; the consuming repository keeps the folder out of
git). The mutation score is a measure of the test suite, not a gate of the pull request: a
green run passes, a red run stops (exit 1).

## Command

```text
just mutation-js-ts
```

The recipe starts the script `tools/gates/mutation_js_ts.py` with `uv run --frozen
python`.

## Parameters

None through the recipe. The script accepts `--root DIR` (the tests use fixture trees and
runtime-built scratch repos with a fake pnpm - the phase-140 pattern).

## Exit codes

The house contract 0/1/2.

- 0: the Stryker run is green (or the repository has no js-ts project - the recipe passes
  vacuously with an informational line).
- 1: a finding - the Stryker run is red.
- 2: an operational error - pnpm missing, no lock file, the wiring missing, a failed
  install.

## Findings and fix

A surviving mutant: strengthen the tests (the report names the mutant and the source). A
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

### 2026-12-29 08:29:54.927+00:00 - Created

The recipe TXT of the `mutation-js-ts` recipe (feat-6, REQ-008): purpose, command, parameters, exit codes, finding interpretation and fix, CI job mapping.
