---
classification: null
created: '2026-12-27T20:29:56.484+01:00'
id: 8d569ccd-0d92-4e1e-87f4-5857e51d357a
status: draft
type: txt
updated: '2026-12-27T20:29:56.484+01:00'
version: 1.0.0
---

# Gate validate

Purpose: every tracked specmgr document of the repository is valid. The gate lints the
tracked Markdown files under `docs/` and `.specmgr/` with `specmgr lint` of the pinned
SPECMGR_VERSION (tools/versions.env): a schema violation, a malformed `## Updates` entry or
an unparseable body fails the document that carries it. Untracked and git-ignored files are
not checked, and Markdown files that are not specmgr documents are counted as skipped. A
run that finds no document fails: a gate that checks nothing protects nothing.

## Command

```text
just validate
```

The recipe starts the gate script `tools/gates/validate.py` with `uv run --frozen python`.

## Parameters

None. The recipe takes no arguments and the script rejects any.

## Exit codes

- 0: every tracked document passes `specmgr lint`.
- 1: at least one document has a parse or schema error; the report names the file and the error.
- 2: the gate cannot decide - a usage error, or no tracked specmgr document found.

## Findings and fix

A finding is one document's lint error: fix the document (the reported schema violation, a
malformed Updates entry, an unparseable section) and re-run `just validate`. The rule set is
the pinned specmgr version; a document that fails only after a version bump is a version
alignment for the owner, not a document edit.

## CI job mapping

The CI job `validate` (.github/workflows/ci.yml) runs `just validate` after the setup
action; the job id is the recipe name. The job belongs to the mandatory gate set.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Updates

<!-- Newest entry first -- prepend new entries directly below this comment. -->

### 2026-12-27 19:31:00.000+00:00 - Created

The recipe TXT of the `validate` gate (feat-4, REQ-002): purpose, command, parameters,
exit codes, finding interpretation and fix, CI job mapping.
