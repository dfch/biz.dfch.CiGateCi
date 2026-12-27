---
classification: null
created: '2026-12-27T20:30:08.677+01:00'
id: 2bc46cec-a7b8-424e-acb2-5b143bbff76c
status: draft
type: txt
updated: '2026-12-27T20:30:08.677+01:00'
version: 1.0.0
---

# Gate check-readme

Purpose: the generated READMEs byte-match their README TXT variants (feat-4, REQ-004;
decision D18). The README content lives in one SpecMgr TXT per language; the make-readme
build copies each variant byte-identically - frontmatter, body and Updates included, no
transform - to README.md (en), README.de.md (de) and README.fr.md (fr). This gate compares
the bytes of every copy with its source: a generated README that differs from its TXT (or
is missing) breaks the rule "the README equals the document minus nothing" that the
byte-identical build rests on. The README TXT of a language is located by the stable marker
token of the convention in its do-not-edit HTML comment (the _lib.readme_sources scan):
exactly one file per language may carry it, under docs/txt/{en,de,fr}.

## Command

```text
just check-readme
```

The recipe starts the gate script `tools/gates/check_readme.py` with `uv run --frozen python`.

## Parameters

None through the recipe. The script accepts `--root DIR` (the fixture tests use it).

## Exit codes

- 0: all three READMEs byte-match their variants.
- 1: a mismatch or a missing copy; the report names the file.
- 2: a source TXT cannot be read - no marker file or more than one per language (an
  ambiguous source cannot be compared), or an unreadable file.

## Findings and fix

A differing README: do not edit the copy - edit the README TXT and run `just make-readme`
(the build is a byte-identical full copy; a hand-edited copy is the violation the gate
exists to catch). Exit 2: fix the source marker - exactly one file per language carries the
marker token, and no other document carries it.

## CI job mapping

The CI job `check-readme` runs `just check-readme`; the job id is the recipe name. The job
was added with the README mechanism (feat-4); the mandatory gate set is unchanged.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard

## Updates

<!-- Newest entry first -- prepend new entries directly below this comment. -->

### 2026-12-27 19:31:00.000+00:00 - Created

The recipe TXT of the `check-readme` gate (feat-4, REQ-002): purpose, command, parameters,
exit codes, finding interpretation and fix, CI job mapping.
