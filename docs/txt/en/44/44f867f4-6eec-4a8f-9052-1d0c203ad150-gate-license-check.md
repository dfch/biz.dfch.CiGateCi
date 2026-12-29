---
classification: null
created: '2026-12-29T09:30:12.265+01:00'
id: 44f867f4-6eec-4a8f-9052-1d0c203ad150
status: draft
type: txt
updated: '2026-12-29T09:30:12.265+01:00'
version: 1.0.0
---

# Gate license-check

Purpose: the licences of the SBOM files against the permitted-licences list, with the
NOTICE and license-attribution check folded in (feat-6-gate-improvement-1-2-0, task
120.120; REQ-002; the SpecMgrDemo and the SpecMgr models). The gate is OPTIONAL and opt-in
per decision D20: the standard ships the recipe, the gate script and the documentation; a
consuming repository enables it in its own justfile and CI. It reads the SBOM files
build/sbom/*.cdx.json of `just sbom` (the recipe has sbom as a prerequisite) and compares
the licence of every component (nested components included) with
tools/license/permitted-licenses.txt (one SPDX licence, or one `licence WITH exception`,
per line) and the table of names tools/license/license-names.txt (a free name => SPDX
expression; the seed maps the free names of the estate). The library license-expression
parses the expressions: OR is permitted when one alternative is permitted, AND when all
parts are permitted, `X WITH Y` is one entry as a whole. The gate fails closed: a
component with no licence, a free name the table does not know, a LicenseRef or a
DocumentRef, or an expression the library cannot parse is NOT KNOWN and stops the gate; a
licence that is known but not in the list is NOT PERMITTED and stops the gate too. The
NOTICE check (the SpecMgr model: the NOTICE lists the direct runtime dependencies; for the
AGPL-family repositories): where a NOTICE file exists at the root, it must list every
direct runtime dependency of the SBOM (a top-level component whose scope is absent or
`required`; the name matching is case-insensitive, `-`, `_` and `.` ignored); a
repository without a NOTICE file skips the check.

## Command

```text
just license-check
```

The recipe runs the gate script `tools/gates/license_check.py` with `uv run --frozen
python`, after the `sbom` prerequisite.

## Parameters

None through the recipe. The script accepts `--root DIR` (the tests use fixture trees).

## Exit codes

The house contract 0/1/2.

- 0: all licences permitted and the NOTICE check complete or skipped.
- 1: at least one licence NOT PERMITTED or NOT KNOWN, or a NOTICE gap; the gate names each
  component and its status.
- 2: an operational error - a file missing or wrong: the SBOM folder, the permitted-
  licences list, the table of names.

## Findings and fix

Every component prints OK or STOP with its status. NOT PERMITTED: add the licence to
tools/license/permitted-licenses.txt as an owner decision, or replace the dependency. NOT
KNOWN: add the free name to tools/license/license-names.txt (`name => SPDX expression`),
or fix the licence metadata at its source. A NOTICE gap: add the direct runtime dependency
to the NOTICE. The two lists are per-repo configuration (the seeds ship with the standard).

## CI job mapping

The CI job `license-check` runs `just license-check` with a 20-minute timeout; the job id
is the recipe name. The gate is optional per D20; the adoption is per consuming repository.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Updates

<!-- Newest entry first -- prepend new entries directly below this comment. -->

### 2026-12-29 08:29:54.927+00:00 - Created

The recipe TXT of the `license-check` gate (feat-6, REQ-002): purpose, command, parameters, exit codes, finding interpretation and fix, CI job mapping.
