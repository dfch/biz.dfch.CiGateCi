---
classification: null
created: '2026-12-27T20:30:08.616+01:00'
id: 57565437-3561-4255-bc47-fe58d61498b2
status: draft
type: txt
updated: '2026-12-27T20:30:08.616+01:00'
version: 1.0.0
---

# Gate check-translations

Purpose: the de/fr variants of every document have no drift (feat-4, REQ-006; decision D19).
The gate enumerates the documents under docs/*/en/ and their de/fr variants (git pathspecs,
tracked and not-yet-committed files alike), then calls the specmgr tool
check_translation_drift for every (type, id, language) pair - all pairs in a single uvx
process, SPECMGR_VERSION read from tools/versions.env at runtime, never hardcoded. The
drift tool raises a not-found error when a side is absent, so the gate's own enumeration
reports missing variants and orphan variants (a variant without an EN source) as coverage
WARNs without calling the tool for them. Feat documents are excluded: they are always
English and live under .specmgr/, not under docs/.

## Command

```text
just check-translations
just check-translations --strict
```

The recipe starts the gate script `tools/gates/check_translations.py` with `uv run --frozen python`.

## Parameters

`*args`, forwarded to the script: `--strict` (exit 1 on any finding instead of warning)
and `--root DIR` (the fixture tests point the enumeration at a fixture tree; the gate sets
SPECMGR_DOCS_DIR to the root's docs folder, so the whole check follows the seam).

## Exit codes

- 0: WARN mode completed - with or without WARN lines (the default; the CI job runs the
  plain recipe because check-workflows forbids arguments in run steps).
- 1: --strict and at least one finding (structural drift, staleness or a coverage gap).
- 2: an operational failure - the pinned specmgr cannot run, or versions.env is unreadable.

## Findings and fix

Every finding is a WARN line naming the document pair and the kind: structural drift
(missing, extra, reordered or unparseable sections), staleness (the EN updated newer than
the variant's), or coverage (a missing variant, an orphan variant). The fix: create the
missing variant, re-sync the stale one from the updated EN source, remove the orphan - then
re-run. `--strict` turns the same findings into a blocking failure once the translations
are complete.

## CI job mapping

The CI job `check-translations` runs the plain recipe `just check-translations` (no
arguments); the WARN lines are visible in the job log without failing the job (decision
D19).

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Updates

<!-- Newest entry first -- prepend new entries directly below this comment. -->

### 2026-12-27 19:31:00.000+00:00 - Created

The recipe TXT of the `check-translations` gate (feat-4, REQ-002): purpose, command,
parameters, exit codes, finding interpretation and fix, CI job mapping.
