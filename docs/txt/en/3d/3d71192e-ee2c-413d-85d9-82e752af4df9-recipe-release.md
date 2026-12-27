---
classification: null
created: '2026-12-27T20:30:30.786+01:00'
id: 3d71192e-ee2c-413d-85d9-82e752af4df9
status: draft
type: txt
updated: '2026-12-27T20:30:30.786+01:00'
version: 1.0.0
---

# Recipe release

Purpose: publish a standard version - regenerate the manifest with the version recorded
(`--version` and `--write`), pin its sha256 in tools/standard.env, run check-standard,
commit the two marker files (chore(release): vX), tag vX and create the GitHub release with
the manifest as its asset (gh release create). Owner-run and network-dependent (gh); not a
gate.

## Command

```text
just release 1.1.0
```

## Parameters

`version` - the mandatory positional argument: the standard version to publish (the tag and
the release title are `v<version>`).

## Exit codes

- 0: the version is released (manifest, pin, commit, tag, release asset).
- Non-zero: the recipe stops at the first failing step (set -euo pipefail) - a failing
  check-standard, a missing git or gh prerequisite, or a tag or release that already exists;
  the failing step names itself in the output.

## Findings and fix

Not a gate - a failing step is an operational error, not a finding: fix the named problem
(the pin, the commit, the gh auth or the network) and re-run; every step regenerates its
artifact before writing it. Before the run: review the manifest (`just make-manifest`
prints it without writing) and have the working tree clean enough to commit the two marker
files.

## CI job mapping

No CI job - owner-run/local release step. The CI runs on pull requests and
protected-branch pushes; it never creates the tag or the release.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- SOP acf6bf2c-3863-4884-b951-fc65b509c10d: Adopting the CI Gate Standard

## Updates

<!-- Newest entry first -- prepend new entries directly below this comment. -->

### 2026-12-27 19:31:00.000+00:00 - Created

The recipe TXT of the `release` recipe (feat-4, REQ-002): purpose, command, parameters,
exit codes, finding interpretation and fix, CI job mapping.
