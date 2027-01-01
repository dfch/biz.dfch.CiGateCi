---
classification: null
created: '2026-12-27T20:30:08.482+01:00'
id: 9fdd05c8-1c77-45a6-84b4-18f1f4a41198
status: draft
type: txt
updated: '2026-12-29T21:28:31.865+01:00'
version: 1.0.0
---

# Gate reuse-lint

Purpose: the repository complies with the REUSE Specification 3.3 (feat-1, REQ-005): every
file has its copyright and licence (MIT), in a header comment or in an annotation of
REUSE.toml, and every licence has its text in LICENSES/. The tool is reuse of
REUSE_VERSION (tools/versions.env) with uvx and the charset-normalizer extra, so no libmagic
is needed. reuse skips the files that .gitignore ignores and lists the files of untracked
folders, so a local run also checks new files before their commit (and can report build
output inside a new, untracked folder; it is gone once the folder is tracked).

The annotation scope stays on the files that cannot carry a header (feat-6, REQ-009): reuse
lint stays the per-file licence check, and the SPDX listing (`reuse spdx`) stays a release
artifact - not a gate input. The packs/** annotation narrows to the pack READMEs when a pack
carries a file that carries its own SPDX header: the file keeps its own SPDX header (the
broader condition of decision D28, recorded explicitly in D34 - the literal "gate script"
of REQ-009 is read as this condition). The condition holds since packs/python carries the
dead-code whitelist packs/python/deadcode-whitelist/whitelist.py, which carries its own
header; the annotation covers packs/*/README.md.

## Command

```text
just reuse-lint
```

The recipe starts the gate script `tools/gates/reuse_lint.py` with `uv run --frozen python`.

## Parameters

None. The recipe takes no arguments and the script rejects any.

## Exit codes

- 0: every file is SPDX-compliant.
- 1: at least one file misses or misformats its copyright or licence; reuse names the file
  and the problem.
- 2: the gate cannot decide - the pinned reuse cannot run.

## Findings and fix

Add the SPDX header (copyright and licence) to the named file, or annotate it in REUSE.toml
when the file cannot carry a header (a generated file - the pattern of the generated README
variants), and keep LICENSES/MIT.txt. Re-run `just reuse-lint` until it passes.

## CI job mapping

The CI job `reuse-lint` runs `just reuse-lint`; the job id is the recipe name. The job
belongs to the mandatory gate set.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Updates

<!-- Newest entry first -- prepend new entries directly below this comment. -->

### 2026-12-29 11:27:12.469+00:00 - The narrowing condition stated as it is

The documentation stated the packs/** narrowing condition as "when a pack carries a gate
script" and justified it with whitelist.py - which is not a gate script (feat-6 doc-fix
round, finding E1). The wording aligns with the broader condition the plan records (the
decisions D28, D34: a pack-carried file that carries its own SPDX header; the literal
"gate script" of REQ-009 is read as this condition). REUSE.toml carries the same wording.

### 2026-12-29 08:34:00.000+00:00 - The REUSE annotation scope rule

The packs/** narrowing rule of REQ-009 recorded: the annotation narrows to the pack READMEs
when a pack carries a gate script and the script gets an own SPDX header; reuse lint stays
the per-file licence check and the SPDX listing (reuse spdx) stays a release artifact
(feat-6, task 170.120).

### 2026-12-27 19:31:00.000+00:00 - Created

The recipe TXT of the `reuse-lint` gate (feat-4, REQ-002): purpose, command, parameters,
exit codes, finding interpretation and fix, CI job mapping.
