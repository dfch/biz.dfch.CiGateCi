---
classification: null
created: '2026-12-27T20:29:56.710+01:00'
id: 122b6622-e21e-43a9-ac42-2814912da75a
status: draft
type: txt
updated: '2026-12-27T20:29:56.710+01:00'
version: 1.0.0
---

# Gate check-workflows

Purpose: the workflows are correct and each job runs one gate (feat-1, REQ-001/REQ-005).
Two checks, both must pass: the shape of each workflow (permissions exactly
`contents: read`; each job has steps and exactly one `run:` step, which is exactly
`just <job id>` with the job id a recipe of the justfile; a job `name:` equals its id; a
run step carries only name/run/env and no step has `shell:`; a pull_request_target workflow
never checks out the head of the pull request and every checkout sets
persist-credentials false), and actionlint with shellcheck in the pinned ACTIONLINT_IMAGE
container of tools/versions.env, without network, with the repository mounted read-only.

## Command

```text
just check-workflows
```

The recipe starts the gate script `tools/gates/check_workflows.py` with `uv run --frozen python`.

## Parameters

None through the recipe. The script accepts optional workflow files and `--justfile FILE`
(the fixture tests use them; given files must be inside the repository, they are mounted
into the container).

## Exit codes

- 0: the shape checks and actionlint pass. A repository without workflow files passes with
  the message "no workflows" - the fixture path, not a skip of this repository.
- 1: at least one shape violation or actionlint finding; the report names the job, the file
  and the line.
- 2: the gate cannot decide - a workflow cannot be parsed, or the pinned container or tool
  is missing.

## Findings and fix

A shape finding: fix the workflow YAML to the contract - one recipe per job, the security
baseline of Step 6 of the SOP. An actionlint finding: fix the workflow or the local action
it names. Do not add network access to the container and do not move gate logic into YAML.

## CI job mapping

The CI job `check-workflows` runs `just check-workflows`; the job id is the recipe name.
The job belongs to the mandatory gate set.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Updates

<!-- Newest entry first -- prepend new entries directly below this comment. -->

### 2026-12-27 19:31:00.000+00:00 - Created

The recipe TXT of the `check-workflows` gate (feat-4, REQ-002): purpose, command,
parameters, exit codes, finding interpretation and fix, CI job mapping.
