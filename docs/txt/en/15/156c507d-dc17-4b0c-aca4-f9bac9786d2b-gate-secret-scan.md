---
classification: null
created: '2026-12-27T20:30:08.420+01:00'
id: 156c507d-dc17-4b0c-aca4-f9bac9786d2b
status: draft
type: txt
updated: '2026-12-27T20:30:08.420+01:00'
version: 1.0.0
---

# Gate secret-scan

Purpose: no secret (token, key, password) in any commit of the git history (feat-1, REQ-005;
feat-4, REQ-001). betterleaks v2 scans every commit of the history (`betterleaks git`) in
the pinned BETTERLEAKS_IMAGE container of tools/versions.env, without network, in detection
mode only: --redact prints the findings redacted and --exit-code 1 exits non-zero on a
finding; -v/--validate and -a/--analyze would check the credentials against provider APIs
and are never used. This repository runs no scanner config, so the embedded default rules
apply. The repository is mounted read-only; in a git worktree the common git dir is mounted
at the same path, so the full history is walked. CI must check out the full history
(fetch-depth: 0) - a shallow clone would hide commits.

## Command

```text
just secret-scan
```

The recipe starts the gate script `tools/gates/secret_scan.py` with `uv run --frozen python`.

## Parameters

None through the recipe. The script accepts `--root DIR` (the tests build scratch repos at
runtime, outside the working tree).

## Exit codes

- 0: no leaks found.
- 1: betterleaks found at least one secret in the history; the output is redacted and names
  the rule, the file path and the commit.
- 2: the gate cannot decide - Docker or the pinned container is missing, or the repository
  cannot be read.

## Findings and fix

A finding names the rule, the file path and the commit that introduced the match; verify the
match by hand. A real secret must be rotated AND removed from the history - the finding
lives in the commit, so a new commit does not fix it: amend or rebase a local-only commit,
or filter the history for a pushed one. An example or test literal that is not a real
credential is assembled from concatenated fragments so the scanner does not match it (the
pattern of tests/test_secret_scan.py). The gate is never silenced by adding a scanner config
without an owner decision.

## CI job mapping

The CI job `secret-scan` runs `just secret-scan` with fetch-depth 0 and a 20-minute
timeout; the job id is the recipe name. The job belongs to the mandatory gate set.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Updates

<!-- Newest entry first -- prepend new entries directly below this comment. -->

### 2026-12-27 19:31:00.000+00:00 - Created

The recipe TXT of the `secret-scan` gate (feat-4, REQ-002): purpose, command, parameters,
exit codes, finding interpretation and fix, CI job mapping.
