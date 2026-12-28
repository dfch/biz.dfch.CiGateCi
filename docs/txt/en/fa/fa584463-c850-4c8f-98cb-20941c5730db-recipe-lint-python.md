---
classification: null
created: '2026-12-27T20:30:27.500+01:00'
id: fa584463-c850-4c8f-98cb-20941c5730db
status: draft
type: txt
updated: '2026-12-27T20:30:27.500+01:00'
version: 1.0.0
---

# Recipe lint-python

Purpose: the Python files pass ruff - the format check (`ruff format --check .`) and the
linter (`ruff check .`), both on the locked environment (`uv run --frozen`). It is a lint
step of the repository, not a gate script: the recipe runs the tools directly.

## Command

```text
just lint-python
```

## Parameters

None.

## Exit codes

- 0: format and check clean.
- 1: ruff reports at least one formatting difference or lint finding (ruff's own exit code).
- Non-zero also when the pinned toolchain cannot start (an operational failure of uv/ruff).

## Findings and fix

The output names the file and the rule: run `uv run --frozen ruff format .` to apply the
formatting the formatter wants, and fix the check findings (or suppress them with a
documented noqa where the rule does not fit); re-run `just lint-python` until green.

## CI job mapping

The CI job `lint-python` runs `just lint-python` after the setup action; the job id is the
recipe name.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Updates

<!-- Newest entry first -- prepend new entries directly below this comment. -->

### 2026-12-27 19:31:00.000+00:00 - Created

The recipe TXT of the `lint-python` recipe (feat-4, REQ-002): purpose, command,
parameters, exit codes, finding interpretation and fix, CI job mapping.
