---
classification: null
created: '2027-01-01T06:58:04.713+01:00'
id: 3c45c0d3-a768-41a1-a46d-bb0f057379cc
status: draft
type: txt
updated: '2027-01-01T06:58:04.713+01:00'
version: 1.0.0
---

# Recipe release-publish

Purpose: step 2 of 2 of a standard release, run on `main` after the `release/*` pull
request is merged - verify that `main` is clean and at origin/main, that
tools/standard.env records the version and that check-standard passes, then tag vX, push
the tag and create the GitHub release with the manifest as its asset
(gh release create --verify-tag). Tags come only from `main`: the recipe refuses to run on
any other branch. Owner-run and network-dependent (git push, gh); not a gate.

## Command

```text
just release-publish 1.2.1
```

## Parameters

`version` - the mandatory positional argument: the standard version to publish (the tag and
the release title are `v<version>`); it must equal STANDARD_VERSION in tools/standard.env,
which `just release-prepare <version>` wrote on the release branch.

## Exit codes

- 0: the version is published (tag on `main`, tag pushed, GitHub release with the manifest
  asset).
- 1: a precondition failed - the current branch is not `main`, the working tree is not
  clean, `main` is not at origin/main, tools/standard.env records another version, or the
  tag `v<version>` already exists (locally or on origin).
- Non-zero otherwise: the recipe stops at the first failing step (set -euo pipefail) - a
  failing check-standard, the tag push, or gh (auth, network, an existing release); the
  failing step names itself in the output.

## Findings and fix

Not a gate - a failing step is an operational error, not a finding: fix the named problem
and re-run. A STANDARD_VERSION mismatch means the release commit is missing on `main`: run
`just release-prepare <version>` on the release branch and merge its pull request first.
If the tag was pushed but gh failed, create the release by hand for the existing tag
(`gh release create v<version> tools/standard-manifest.json --verify-tag`). After the run,
merge `main` back into `dev`.

## CI job mapping

No CI job - owner-run/local release step. The CI runs on pull requests and
protected-branch pushes; it never creates the tag or the release.

## Related documents

- TXT 3d71192e-ee2c-413d-85d9-82e752af4df9: Recipe release-prepare
- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- SOP acf6bf2c-3863-4884-b951-fc65b509c10d: Adopting the CI Gate Standard

## Updates

<!-- Newest entry first -- prepend new entries directly below this comment. -->

### 2027-01-01 05:50:00.000+00:00 - Created

The recipe TXT of the `release-publish` recipe: the owner decided that tags come only from
`main`, so the former `release` recipe is split into release-prepare (the release branch)
and release-publish (`main`).
