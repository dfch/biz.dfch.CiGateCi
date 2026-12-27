---
classification: null
created: '2026-12-27T20:30:27.731+01:00'
id: fea671ae-d6fe-4308-b01a-ee3470f8d060
status: draft
type: txt
updated: '2026-12-27T20:30:27.731+01:00'
version: 1.0.0
---

# Recipe make-readme

Purpose: build README.md, README.de.md and README.fr.md - byte-identical full copies
(frontmatter, body and Updates included; no transform, decision D18) of the en/de/fr
variants of the README TXT (feat-4, REQ-004). The README TXT of a language is located by
the stable marker token of the convention in its do-not-edit HTML comment (the
_lib.readme_sources scan): exactly one file per language may carry it, under
docs/txt/{en,de,fr}. It is a build step, not a gate; the check-readme gate polices the
result in CI.

## Command

```text
just make-readme
```

The recipe starts the build script `tools/gates/make_readme.py` with `uv run --frozen python`.

## Parameters

None through the recipe. The script accepts `--root DIR` (the fixture tests use it).

## Exit codes

- 0: every variant file exists and was copied.
- 1: a variant TXT is missing or ambiguous (no marker file, or more than one - the source
  cannot be resolved); the report names the language.
- 2: the recipe itself fails (a bad argument, an unwritable target).

## Findings and fix

Not a gate - a failing build is an operational error: exit 1 means the README TXT of the
named language is missing (create it, carrying the marker token exactly once) or duplicated
(remove the duplicate); exit 2 means the target folder or the arguments are wrong. After a
successful build, run `just check-readme` to confirm the copies byte-match.

## CI job mapping

No CI job - owner-run/local build step. The READMEs are committed artifacts; the CI polices
them with check-readme and never rebuilds them.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard

## Updates

<!-- Newest entry first -- prepend new entries directly below this comment. -->

### 2026-12-27 19:31:00.000+00:00 - Created

The recipe TXT of the `make-readme` recipe (feat-4, REQ-002): purpose, command,
parameters, exit codes, finding interpretation and fix, CI job mapping.
