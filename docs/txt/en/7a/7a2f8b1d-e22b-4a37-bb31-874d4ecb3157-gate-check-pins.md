---
classification: null
created: '2026-12-27T20:29:56.602+01:00'
id: 7a2f8b1d-e22b-4a37-bb31-874d4ecb3157
status: draft
type: txt
updated: '2026-12-27T20:29:56.602+01:00'
version: 1.0.0
---

# Gate check-pins

Purpose: every pin is exact and equal to tools/versions.env, the single source of truth for
the tool versions (feat-1, REQ-003/REQ-004). The gate scripts read versions.env; this gate
compares the files that cannot read it. It reports a finding for a missing required key, an
imprecise `*_VERSION` or a malformed `*_IMAGE` in versions.env; a `.python-version` or
`minimum_pre_commit_version` that differs from the pin; a workflow or action `uses:` that is
not a local action, not a digest-pinned container, or not a full-commit-SHA pin with its
version comment; a setup-action input without its version input or with a wrong version; a
local action input whose default is not the pinned value; a `tool==version` text pin with
another version; a container image in tools/ or the justfile without `@sha256:`.

## Command

```text
just check-pins
```

The recipe starts the gate script `tools/gates/check_pins.py` with `uv run --frozen python`.

## Parameters

None through the recipe. The script accepts `--root DIR` (the fixture tests use it).

## Exit codes

- 0: every pin is exact and equal to tools/versions.env.
- 1: at least one pin differs, is missing or is imprecise; each finding names the file, the
  line, the expected and the actual value.
- 2: the gate cannot decide - tools/versions.env is missing or unreadable, or a checked file
  cannot be read.

## Findings and fix

Fix the repeated pin so it equals tools/versions.env - and when the version itself changes,
change versions.env and every place check-pins compares in the same commit - then re-run
`just check-pins`. An imprecise version (1.2 instead of 1.2.3) or a container reference
without a digest is a pinning violation even when the version is right.

## CI job mapping

The CI job `check-pins` runs `just check-pins`; the job id is the recipe name. The job
belongs to the mandatory gate set.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Updates

<!-- Newest entry first -- prepend new entries directly below this comment. -->

### 2026-12-27 19:31:00.000+00:00 - Created

The recipe TXT of the `check-pins` gate (feat-4, REQ-002): purpose, command, parameters,
exit codes, finding interpretation and fix, CI job mapping.
