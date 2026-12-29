---
classification: null
created: '2026-12-29T09:30:31.747+01:00'
id: cc050d7f-b146-49a6-b657-c60741944bdc
status: draft
type: txt
updated: '2026-12-29T09:30:31.747+01:00'
version: 1.0.0
---

# Gate format-js-ts

Purpose: the JavaScript / TypeScript code follows the format check of the project (feat-6-
gate-improvement-1-2-0, task 140.120; REQ-007; the GraphMgr dotnet trio as the model,
packs/js-ts/README.md). The gate detects the js-ts project at the root of the repository
(the dead-code detection marker): package.json. A repository without the marker has no
js-ts project; the gate passes with an informational line (the dead-code "no language"
pattern).

The toolchain of the js-ts pack is pnpm (the pack documents it).

The gate makes the locked install (`pnpm install --frozen-lockfile --ignore-scripts`; the
lock file pnpm-lock.yaml is committed - the "locked restore" of the GraphMgr model) and
then runs the format check of the project: `pnpm run format:check`. The gate verifies
first that package.json carries the `format:check` script (any formatter - prettier or
another - wired by the consuming repository; the roe-manifest precedent: a missing tooling
pin is an operational error with guidance, never a silent pass). The gate never changes a
file: it fails (exit 1) when the check would change something.

## Command

```text
just format-js-ts
```

The recipe starts the gate script `tools/gates/format_js_ts.py` with `uv run --frozen
python`.

## Parameters

None through the recipe. The script accepts `--root DIR` (the tests use fixture trees and
runtime-built scratch repos with a fake pnpm - the phase-140 pattern).

## Exit codes

The house contract 0/1/2.

- 0: the code follows the format check (or the repository has no js-ts project - the gate
  passes vacuously with an informational line).
- 1: a finding - the check would change something.
- 2: an operational error - pnpm missing, no lock file, the script not wired in, the
  install failed.

## Findings and fix

Run the formatter the repository wires (for example `pnpm run format`), review and commit
the changes. A repository without a js-ts project passes vacuously - the gate is for a
consuming repository that carries one.

## CI job mapping

The CI job `format-js-ts` runs `just format-js-ts` with a 15-minute timeout; the job id
is the recipe name. The job belongs to ci.yml; it passes vacuously in a repository without
a js-ts project.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Updates

<!-- Newest entry first -- prepend new entries directly below this comment. -->

### 2026-12-29 08:29:54.927+00:00 - Created

The recipe TXT of the `format-js-ts` gate (feat-6, REQ-007): purpose, command, parameters, exit codes, finding interpretation and fix, CI job mapping.
