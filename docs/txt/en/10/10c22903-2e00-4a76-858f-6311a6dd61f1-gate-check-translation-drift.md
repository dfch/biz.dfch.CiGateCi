---
classification: null
created: '2026-12-28T06:33:48.819+01:00'
id: 10c22903-2e00-4a76-858f-6311a6dd61f1
status: draft
type: txt
updated: '2026-12-28T06:33:48.819+01:00'
version: 1.0.0
---

# Gate check-translation-drift

Purpose: the document variants have no drift and no staleness (feat-4, REQ-006; decisions
D19, D21). The gate discovers the variant languages under docs/ dynamically - the language
path components in ISO-639-1 shape, en excluded - enumerates the EN documents and the
variants of every discovered language, and calls the specmgr tool check_translation_drift
for every complete (type, id, language) pair - all pairs in a single uvx process,
SPECMGR_VERSION read from tools/versions.env at runtime, never hardcoded. A pair with a
hole is skipped silently: existence is the coverage gate's job (check-translation-coverage,
REQ-009). A language the pinned specmgr has no heading table for is an informational skip:
the gate probes the heading table before the tool call, prints an INFO line, and the pairs
of that language are skipped; the skip never counts toward --strict. Feat documents are
excluded: they are always English and live under .specmgr/, not under docs/.

## Command

```text
just check-translation-drift
just check-translation-drift --strict
```

The recipe starts the gate script `tools/gates/check_translation_drift.py` with `uv run --frozen python`.

## Parameters

`*args`, forwarded to the script: `--strict` (exit 1 on any finding instead of warning)
and `--root DIR` (the fixture tests point the enumeration and the drift tool at a fixture
tree; the gate sets SPECMGR_DOCS_DIR to the root's docs folder, so the whole check follows
the seam).

## Exit codes

- 0: WARN mode completed - with or without WARN lines (the default; the CI job runs the
  plain recipe because check-workflows forbids arguments in run steps).
- 1: --strict and at least one finding (structural drift, staleness or a per-pair error
  of the drift tool).
- 2: an operational failure - the pinned specmgr cannot run, versions.env is unreadable,
  or no EN document exists under docs/ (a gate that checks nothing protects nothing).

## Findings and fix

The WARN lines name the document pair and the kind: structural drift (missing, extra,
reordered or unparseable sections), staleness (the EN updated newer than the variant's),
or the drift tool raised on the pair. The INFO lines are the informational skips: a
variant language the pinned specmgr has no heading table for - its pairs are skipped and
the skip never counts toward --strict. The fix: re-sync the drifted or stale variant from
the updated EN source; an unsupported language needs its heading table in specmgr (or the
language leaves docs/). `--strict` turns the WARN lines into a blocking failure.

## CI job mapping

The CI job `check-translation-drift` runs the plain recipe `just check-translation-drift`
(no arguments); the WARN lines are visible in the job log without failing the job
(decision D19).

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Updates

<!-- Newest entry first -- prepend new entries directly below this comment. -->

### 2026-12-28 05:33:30.000+00:00 - Created

The recipe TXT of the `check-translation-drift` gate (feat-4, REQ-002; decision D21, the
split of the original check-translations gate): purpose, command, parameters, exit codes,
finding interpretation and fix, CI job mapping.
