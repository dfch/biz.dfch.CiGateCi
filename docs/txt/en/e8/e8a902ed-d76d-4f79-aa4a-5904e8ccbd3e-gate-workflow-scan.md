---
classification: null
created: '2026-12-27T20:29:56.766+01:00'
id: e8a902ed-d76d-4f79-aa4a-5904e8ccbd3e
status: draft
type: txt
updated: '2026-12-27T20:29:56.766+01:00'
version: 1.0.0
---

# Gate workflow-scan

Purpose: the workflows, the local actions and the Dependabot configuration have no security
findings of zizmor (feat-1, REQ-005) - template injection, too wide permissions, credentials
kept after the checkout, and in .github/dependabot.yml a missing cooldown. zizmor of
ZIZMOR_VERSION (tools/versions.env) runs with uvx, offline - only the audits that need no
GitHub API - and is configured by .github/zizmor.yml (given with --config, so it also
applies to paths outside .github/).

## Command

```text
just workflow-scan
```

The recipe starts the gate script `tools/gates/workflow_scan.py` with `uv run --frozen python`.

## Parameters

None through the recipe. With paths the script scans the given paths instead of the
repository's .github/ tree (the tests use this).

## Exit codes

- 0: no zizmor finding. A repository without workflows and local actions passes with the
  message "no workflows" - the fixture path, not a skip of this repository.
- 1: at least one zizmor finding; the report names the audit id, the file and the line.
- 2: the gate cannot decide - the pinned zizmor cannot run or a path cannot be read.

## Findings and fix

Each finding carries the zizmor audit id and its remediation hint: apply it in the workflow,
the local action or the Dependabot file named. Keep the scan offline: an audit that needs the
GitHub API is not configured here, and a finding is never silenced by removing the config.

## CI job mapping

The CI job `workflow-scan` runs `just workflow-scan`; the job id is the recipe name. The
job belongs to the mandatory gate set.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Updates

<!-- Newest entry first -- prepend new entries directly below this comment. -->

### 2026-12-27 19:31:00.000+00:00 - Created

The recipe TXT of the `workflow-scan` gate (feat-4, REQ-002): purpose, command, parameters,
exit codes, finding interpretation and fix, CI job mapping.
