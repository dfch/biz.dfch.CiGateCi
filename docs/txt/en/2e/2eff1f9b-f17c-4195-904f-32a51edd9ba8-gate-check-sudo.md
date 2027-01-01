---
classification: null
created: '2026-12-27T20:29:56.652+01:00'
id: 2eff1f9b-f17c-4195-904f-32a51edd9ba8
status: draft
type: txt
updated: '2026-12-27T20:29:56.652+01:00'
version: 1.0.0
---

# Gate check-sudo

Purpose: no script of the project runs a command with sudo (feat-1, REQ-005) - a gate or a
recipe must work with the rights of the user, locally and in CI. Without arguments the gate
checks the tracked and not-git-ignored files of tools/, .github/, .specmgr/feat/*/bin/ and
the justfile; the fixture folders (they use sudo on purpose) and the gate itself (it names
the command) are excluded. A finding is the word sudo at the start of a command, on a line
that is not a comment line.

## Command

```text
just check-sudo
```

The recipe starts the gate script `tools/gates/check_sudo.py` with `uv run --frozen python`.

## Parameters

None through the recipe. With arguments the script checks only the given files (the tests
use this).

## Exit codes

- 0: no sudo invocation found.
- 1: at least one line runs a command with sudo; the finding names the file and the line.
- 2: the gate cannot decide - a checked file cannot be read.

## Findings and fix

Remove the sudo from the named line: run the command with the rights of the user, which is
the rule the gate enforces. A match inside a comment or inside the fixtures is not a
finding; a finding on a live script is a design error, not a suppression candidate.

## CI job mapping

The CI job `check-sudo` runs `just check-sudo`; the job id is the recipe name. The job
belongs to the mandatory gate set.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard

## Updates

<!-- Newest entry first -- prepend new entries directly below this comment. -->

### 2026-12-27 19:31:00.000+00:00 - Created

The recipe TXT of the `check-sudo` gate (feat-4, REQ-002): purpose, command, parameters,
exit codes, finding interpretation and fix, CI job mapping.
