---
classification: null
created: '2026-12-29T09:30:42.828+01:00'
id: 41cec6bd-3373-4a2b-bd12-aa9447c631b5
status: draft
type: txt
updated: '2026-12-29T09:30:42.828+01:00'
version: 1.0.0
---

# Gate breaking-changes

Purpose: the breaking changes of the OpenAPI contract, with oasdiff (feat-6-gate-
improvement-1-2-0, task 150.120; REQ-008; the SpecMgrDemo model; decision D26). The gate
runs ONLY where a consuming repository carries a contract (default contracts/openapi.yaml):
a repository without one passes vacuously with an informational line (this repository
carries none - the gate passes here vacuously, the dead-code "no language" pattern). It
compares the contract with the merge base of the target branch (--base, else
$GITHUB_BASE_REF of a pull request as `origin/<ref>`, else origin/dev: a pull request to
dev compares with dev, a release pull request to main with main - the SpecMgrDemo justfile
model): neither the base nor HEAD has the contract -> the vacuous pass; the base has none
and HEAD has one -> the pull request adds the contract, the gate passes; the base has one
and HEAD does not -> a deleted contract is a breaking change of the whole interface, the
gate stops (exit 1); both have it -> the comparison runs.

The comparison carries the SpecMgrDemo policy IN FULL (decision D26): oasdiff is a
checksummed download (OASDIFF_VERSION/OASDIFF_SHA256 of tools/versions.env; Linux x86_64
only; OASDIFF_BIN names another binary and skips the install - the test seam). The severity
levels file (tools/breaking/oasdiff-severity-levels.txt) sets the level err for the removals
of a response property, of a response and of an enum value of a response. The gate runs
`oasdiff breaking <base> <revision> --fail-on ERR` in a new empty folder without the
OASDIFF_* variables (a repository config file cannot switch the check off). For each entry
of the ignore file (tools/breaking/breaking-changes-ignore.txt; four items per line
`<METHOD> <path> <the change> | <cause> | #<issue> | <release>`) it starts oasdiff again
with that one entry; the changes that go away are the changes the entry ignores (the gate
uses the matching of oasdiff, not its own copy of the rule). A change of the level error
that no entry ignores stops the gate (exit 1). If at least one entry is used, `info.version`
of the revision must be higher than the one of the base (Semantic Versioning 2.0.0
precedence; base 0.x: the minor must go up, base 1.x: the major must go up). An entry that
matches no change is a WARNING (the owner removes it).

## Command

```text
just breaking-changes
```

The recipe starts the gate script `tools/gates/breaking_changes.py` with `uv run --frozen
python`.

## Parameters

`*args`, forwarded to the script: `--root DIR`, `--base REF` (the base of the
comparison), `--contract PATH` (the contract path relative to the repository), `--ignore
PATH` (the ignore file), `--severity-levels PATH` (the severity levels file).

## Exit codes

The house contract 0/1/2.

- 0: pass - no contract (the vacuous pass), the pull request adds the contract, no breaking
  change, or every breaking change is ignored with a version bump (stale entries warn).
- 1: a stop - a breaking change that no entry ignores, a used entry with a version that
  does not go up, an ignore file that is not correct, a deleted contract.
- 2: the gate cannot decide - a base that does not exist or has no merge base with HEAD, a
  missing ignore or severity file, oasdiff that cannot read a file or whose results
  disagree.

## Findings and fix

The stop message names the change and the line the owner can add to the ignore file (the
four-item entry); an accepted breaking change also needs the contract version (`info.version`)
to go up. A stale entry (no change matches it) is a warning: remove the entry from
tools/breaking/breaking-changes-ignore.txt.

## CI job mapping

The CI job `breaking-changes` runs `just breaking-changes` in ci.yml with fetch-depth: 0
(the merge base needs the history, the commit-check precedent) and a 20-minute timeout (the
first run downloads the checksummed oasdiff); the job id is the recipe name. The gate runs
only where the repository carries a contract.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Updates

<!-- Newest entry first -- prepend new entries directly below this comment. -->

### 2026-12-29 08:29:54.927+00:00 - Created

The recipe TXT of the `breaking-changes` gate (feat-6, REQ-008): purpose, command, parameters, exit codes, finding interpretation and fix, CI job mapping.
