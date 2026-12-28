---
classification: null
created: '2026-12-27T20:29:56.548+01:00'
id: 65ba0fb9-4d13-48a8-befd-b160b7f69139
status: draft
type: txt
updated: '2026-12-27T20:29:56.548+01:00'
version: 1.0.0
---

# Gate commit-check

Purpose: the commit messages of a range follow Conventional Commits (feat-1, REQ-005/REQ-009).
The rule has one source: the pygrep hook `conventional-commit` in `.pre-commit-config.yaml`;
the gate reads its entry regex and args and applies them as pre-commit does (--multiline,
--negate), so hook and gate cannot drift. Merge commits are skipped, commits already on a
protected branch (origin/dev, origin/main, origin/release/*) are skipped, and a push run
excludes every protected ref except the pushed one.

## Command

```text
just commit-check
just commit-check origin/dev..HEAD
```

The recipe starts the gate script `tools/gates/commit_check.py` with `uv run --frozen python`.

## Parameters

`*args`: one optional commit range (`<base>..<head>`, e.g. `origin/dev..HEAD`). Without an
argument the range comes from the GitHub event payload in CI (pull_request: base..head;
push: before..after, or after alone for a new branch), else `origin/dev..HEAD`.

## Exit codes

- 0: every checked message matches the hook regex.
- 1: at least one message violates Conventional Commits; the report names the commit.
- 2: the gate cannot decide - an unknown argument, a missing or unreadable event payload, or
  a base/head commit that is not in the clone (fail closed).

## Findings and fix

The finding names the offending commit and its message: rewrite the message into the
Conventional Commits form the hook regex defines (git rebase, or git commit --amend for the
tip) and re-run. A finding about the range (an unknown commit) points at the checkout depth:
the CI job checks out with fetch-depth 0.

## CI job mapping

The CI job `commit-check` runs `just commit-check` with fetch-depth 0 and
persist-credentials false; the job id is the recipe name. The job belongs to the mandatory
gate set.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard

## Updates

<!-- Newest entry first -- prepend new entries directly below this comment. -->

### 2026-12-27 19:31:00.000+00:00 - Created

The recipe TXT of the `commit-check` gate (feat-4, REQ-002): purpose, command, parameters,
exit codes, finding interpretation and fix, CI job mapping.
