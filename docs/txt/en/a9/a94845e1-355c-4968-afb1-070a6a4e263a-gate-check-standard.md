---
classification: null
created: '2026-12-27T20:30:08.542+01:00'
id: a94845e1-355c-4968-afb1-070a6a4e263a
status: draft
type: txt
updated: '2026-12-27T20:30:08.542+01:00'
version: 1.0.0
---

# Gate check-standard

Purpose: the copied standard files match the vendored manifest (feat-1, REQ-006; the marker).
biz.dfch.CiGateCi publishes, per release tag, a manifest with the per-file sha256 of every
file an adopter copies. A consuming repository vendors that manifest
(tools/standard-manifest.json), pins its sha256 in tools/standard.env and lists accepted
deviations in tools/standard-deviations.txt. This gate checks the local copies against the
vendored manifest, offline (no network, no token): the sha256 of the vendored manifest
equals the pin (else a stale or tampered manifest fails); every file of the manifest is
present with a matching sha256; drift listed in the deviations baseline is accepted (warns);
drift that is not listed fails; a baseline entry with no drift any more is a
stale-deviation warning (remove it). The manifest covers machine files only - the SOP is
free to copy and modify per project.

## Command

```text
just check-standard
```

The recipe starts the gate script `tools/gates/check_standard.py` with `uv run --frozen python`.

## Parameters

None through the recipe. The script accepts `--root DIR` (the fixture tests use it).

## Exit codes

- 0: no unlisted drift (accepted deviations and stale-deviation warnings may print).
- 1: unlisted drift, a missing file, or a manifest whose sha256 differs from the pin.
- 2: the gate cannot decide - standard.env, the manifest or the deviations file is missing
  or unreadable.

## Findings and fix

A changed or missing file: restore it from the adopted standard version, or record the
accepted deviation in tools/standard-deviations.txt (one path per line, or
`path: reason`) when the deviation is deliberate. A stale manifest pin: `just make-manifest
--write` prints the new STANDARD_MANIFEST_SHA256 - put it in tools/standard.env (the
release recipe does this at tag time). A stale deviation entry: remove it from the baseline.

## CI job mapping

The CI job `check-standard` runs `just check-standard`; the job id is the recipe name. The
job belongs to the mandatory gate set.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- SOP acf6bf2c-3863-4884-b951-fc65b509c10d: Adopting the CI Gate Standard

## Updates

<!-- Newest entry first -- prepend new entries directly below this comment. -->

### 2026-12-27 19:31:00.000+00:00 - Created

The recipe TXT of the `check-standard` gate (feat-4, REQ-002): purpose, command,
parameters, exit codes, finding interpretation and fix, CI job mapping.
