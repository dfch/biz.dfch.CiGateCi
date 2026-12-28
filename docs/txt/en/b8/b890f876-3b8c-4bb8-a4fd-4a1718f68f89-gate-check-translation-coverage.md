---
classification: null
created: '2026-12-28T06:33:51.917+01:00'
id: b890f876-3b8c-4bb8-a4fd-4a1718f68f89
status: draft
type: txt
updated: '2026-12-28T06:33:51.917+01:00'
version: 1.0.0
---

# Gate check-translation-coverage

Purpose: every EN document has a variant in every mandated language, and no orphan variant
exists (feat-4, REQ-009; decisions D19, D21). The mandated set is the repository
configuration tools/translation-languages.txt - one ISO code per line, the repo's
configuration, not manifest-covered, the same status as versions.env. The gate enumerates
the EN documents and the variants of every language discovered under docs/ (pure git
enumeration, no specmgr dependency, no tool process of any kind) and warns when an EN
document lacks a variant in a mandated language and when an orphan variant - a variant
whose (type, id) has no EN source - exists in any language.

## Command

```text
just check-translation-coverage
just check-translation-coverage --strict
```

The recipe starts the gate script `tools/gates/check_translation_coverage.py` with `uv run --frozen python`.

## Parameters

`*args`, forwarded to the script: `--strict` (exit 1 on any finding instead of warning)
and `--root DIR` (the fixture tests point the enumeration at a fixture tree; the config
and the documents are read from that root).

## Exit codes

- 0: WARN mode completed - with or without WARN lines (the default; the CI job runs the
  plain recipe because check-workflows forbids arguments in run steps).
- 1: --strict and at least one finding (a missing mandated variant, an orphan variant, a
  duplicate document).
- 2: an operational failure - the config is missing or unreadable, a config line has the
  wrong form, or no EN document exists under docs/ (a gate that checks nothing protects
  nothing).

## Findings and fix

The WARN lines name the document and the kind: a missing mandated variant (an EN document
without its variant in one of the mandated languages), an orphan variant (a variant whose
(type, id) has no EN source, in any language - the enumeration covers every language), or
a duplicate document (the first one wins). The fix: create the missing variant through the
specmgr MCP, re-sync it when the EN source changes, remove the orphan - then re-run.
`--strict` turns the WARN lines into a blocking failure.

## CI job mapping

The CI job `check-translation-coverage` runs the plain recipe
`just check-translation-coverage` (no arguments); the WARN lines are visible in the job
log without failing the job (decision D19).

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Updates

<!-- Newest entry first -- prepend new entries directly below this comment. -->

### 2026-12-28 05:33:30.000+00:00 - Created

The recipe TXT of the `check-translation-coverage` gate (feat-4, REQ-002; decision D21,
the split of the original check-translations gate): purpose, command, parameters, exit
codes, finding interpretation and fix, CI job mapping.
