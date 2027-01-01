---
classification: null
created: '2026-12-27T20:30:30.786+01:00'
id: 3d71192e-ee2c-413d-85d9-82e752af4df9
status: draft
type: txt
updated: '2027-01-01T07:01:55.311+01:00'
version: 1.0.0
---

# Recipe release-prepare

Purpose: step 1 of 2 of a standard release, run on a `release/*` branch - regenerate the
manifest with the version recorded (`--version` and `--write`), pin its sha256 in
tools/standard.env, run check-standard and commit the two marker files
(chore(release): vX). It creates no tag and no GitHub release: tags come only from `main`,
so step 2 (`just release-publish`) runs on `main` after the release branch is merged.
Owner-run; not a gate.

## Command

```text
just release-prepare 1.2.1
```

## Parameters

`version` - the mandatory positional argument: the standard version to prepare (the
commit subject is `chore(release): v<version>`; the tag `v<version>` follows in step 2).

## Exit codes

- 0: the release commit is on the release branch (manifest and pin).
- 1: a precondition failed - the current branch is not `release/*`, the working tree is not
  clean, the tag `v<version>` already exists (locally or on origin), or tools/standard.env
  already records the version (the release is prepared - no second release commit).
- Non-zero otherwise: the recipe stops at the first failing step (set -euo pipefail) - a
  failing check-standard or a failing git step; the failing step names itself in the output.

## Findings and fix

Not a gate - a failing step is an operational error, not a finding: fix the named problem
and re-run. Before the run: review the manifest (`just make-manifest` prints it without
writing) and commit everything else. The release flow: cut `release/x.y` from `dev`, run
this recipe, push the branch, open the pull request into `main` (check-branch-flow
requires the `release/*` head), merge it with a merge commit, run
`just release-publish <version>` on `main`, then merge `main` back into `dev`.

## CI job mapping

No CI job - owner-run/local release step. The pull request into `main` runs the full CI on
the release commit; check-standard passes only with the regenerated manifest.

## Related documents

- TXT 3c45c0d3-a768-41a1-a46d-bb0f057379cc: Recipe release-publish
- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- SOP acf6bf2c-3863-4884-b951-fc65b509c10d: Adopting the CI Gate Standard

## Updates

<!-- Newest entry first -- prepend new entries directly below this comment. -->

### 2027-01-01 05:50:00.000+00:00 - Split into release-prepare and release-publish

The owner decided that tags come only from `main`: the former `release` recipe is split.
This recipe keeps the manifest, the pin and the release commit on the `release/*` branch;
`release-publish` tags and publishes from `main` after the merge.

### 2026-12-27 19:31:00.000+00:00 - Created

The recipe TXT of the `release` recipe (feat-4, REQ-002): purpose, command, parameters,
exit codes, finding interpretation and fix, CI job mapping.
