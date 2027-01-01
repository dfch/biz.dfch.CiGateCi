---
classification: null
created: '2026-12-27T20:30:27.598+01:00'
id: 8d14531a-1802-42de-a6b3-f88d11bac171
status: draft
type: txt
updated: '2027-01-01T06:59:59.560+01:00'
version: 1.0.0
---

# Recipe make-manifest

Purpose: build tools/standard-manifest.json - the per-file sha256 of every standard file
listed in tools/standard-files.txt (feat-1, REQ-006; the marker). The tool prints the
manifest's sha256, which goes into tools/standard.env as STANDARD_MANIFEST_SHA256. It is a
build step, not a gate.

## Command

```text
just make-manifest
just make-manifest --write
just make-manifest --version 1.1.0 --write
```

## Parameters

`*args`, forwarded to tools/release/make-manifest.py: `--version V` (the standard version
to record; default 0.0.0, the pre-release) and `--write` (write tools/standard-manifest.json
instead of printing it to stdout).

## Exit codes

- 0: the manifest is generated (and its sha256 printed).
- 1: the manifest cannot be built - tools/standard-files.txt is missing (the script's own
  error path).
- 2: invalid arguments (argparse).

## Findings and fix

Not a gate - it has no findings; its output is the manifest and its sha256. The
regeneration rides with the phase-end commit that touches a manifest-covered file (the
justfile, tools/gates/*.py and tools/release/*.py are covered by the list), so every phase
boundary keeps check-standard green; the recorded standard_version stays 0.0.0 until the
release-prepare recipe writes the release version (cosmetic - check-standard never reads that
field).

## CI job mapping

No CI job - owner-run/local build step; the release-prepare recipe repeats the regeneration on
the release branch.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- SOP acf6bf2c-3863-4884-b951-fc65b509c10d: Adopting the CI Gate Standard

## Updates

<!-- Newest entry first -- prepend new entries directly below this comment. -->

### 2026-12-27 19:31:00.000+00:00 - Created

The recipe TXT of the `make-manifest` recipe (feat-4, REQ-002): purpose, command,
parameters, exit codes, finding interpretation and fix, CI job mapping.
