---
classification: null
created: '2026-12-29T09:30:21.661+01:00'
id: d0bdc6a5-8da7-4de8-82ca-4193f1d2c237
status: draft
type: txt
updated: '2026-12-29T09:30:21.661+01:00'
version: 1.0.0
---

# Gate check-branch-flow

Purpose: a pull request into `main` comes from a `release/*` branch of this repository
(feat-6-gate-improvement-1-2-0, task 140.110; REQ-006; the GraphMgr precedent). The branch
model: feature branches are merged into `dev`; a release branch `release/x.y` is created
from `dev` and merged into `main`; `main` only ever receives merges from `release/*` of
this repository. The rulesets cannot restrict the head branch of a pull request, so the
gate does it as a required check. On a pull request event the gate does not trust the
stored event payload: it takes only the pull request number and the repository from the
payload ($GITHUB_EVENT_PATH) and reads the CURRENT state of the pull request from the REST
API (`GET /repos/{owner}/{repo}/pulls/{number}`, with $GITHUB_TOKEN at $GITHUB_API_URL),
so a re-run of an old job checks the base of today, not the base of the event. If the base
ref is `main`, the head ref must start with `release/` (and have a name after it), and
the head repository must be the base repository (a fork branch named `release/x` fails,
and so does a head without a repository - a deleted fork). Pull requests into `dev`,
`release/*` or another branch are not restricted. For the activity type `edited` with a
changed base, `changes.base.ref.from` is the old base and is only printed.

## Command

```text
just check-branch-flow
just check-branch-flow --base REF --head REF
```

The recipe starts the gate script `tools/gates/check_branch_flow.py` with `uv run --frozen
python`.

## Parameters

`*args`, forwarded to the script: `--base REF --head REF` simulates a pull request
locally, without the API and without a token (both are needed; they take precedence over
the event); `--base-repo OWNER/NAME` and `--head-repo OWNER/NAME` compare the
repositories as for an event (without them the simulated head is in the base repository).

## Exit codes

The house contract 0/1/2, fail closed.

- 0: pass - the pull request follows the branch model, or there is no pull request to
  check (a push event, any other event, a local run without an event).
- 1: a finding - the pull request does not follow the branch model (a non-release head into
  `main`, a fork head, a head without a repository).
- 2: the gate cannot decide (fail closed) - a pull request or push event whose payload is
  missing or unreadable, a pull request event without a number or repository, no
  $GITHUB_TOKEN, a network error, an answer other than HTTP 200, an answer without the
  refs; or a usage error.

## Findings and fix

The finding names the head and base refs of the current state. A non-release pull request
into `main`: open it from a `release/*` branch of this repository (the branch model), or
target another branch. The fail-closed modes are operational: the CI job provides the event
context and the token (pull_request_target with pull-requests:read); a local run passes
without an event.

## CI job mapping

The CI job `check-branch-flow` runs in the workflow branch-flow.yml (pull_request_target
with the activity types opened, reopened, synchronize and edited; the job-level permissions
contents:read plus pull-requests:read; the 15-minute timeout) - NOT in ci.yml: a
pull_request_target trigger there would run all ci.yml jobs, so the GraphMgr precedent
keeps the trigger isolated to this cheap job. The job id is the recipe name.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Updates

<!-- Newest entry first -- prepend new entries directly below this comment. -->

### 2026-12-29 08:29:54.927+00:00 - Created

The recipe TXT of the `check-branch-flow` gate (feat-6, REQ-006): purpose, command, parameters, exit codes, finding interpretation and fix, CI job mapping.
