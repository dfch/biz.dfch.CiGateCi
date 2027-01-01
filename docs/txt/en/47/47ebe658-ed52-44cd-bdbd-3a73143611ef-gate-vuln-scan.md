---
classification: null
created: '2026-12-29T09:30:12.174+01:00'
id: 47ebe658-ed52-44cd-bdbd-3a73143611ef
status: draft
type: txt
updated: '2026-12-29T09:30:12.174+01:00'
version: 1.0.0
---

# Gate vuln-scan

Purpose: the known vulnerabilities in the dependencies (feat-6-gate-improvement-1-2-0, task
120.110; REQ-002): OSV-Scanner over the SBOM files with the SpecMgrDemo baseline level
gate. The gate is OPT-IN per decision D20: the mandatory nine gates stay offline and
universal; this gate needs the network (api.osv.dev and the checksummed download of the
scanner; OSV_SCANNER_VERSION/OSV_SCANNER_SHA256, Linux x86_64). It reads the SBOM files
build/sbom/*.cdx.json of `just sbom` (the recipe has sbom as a prerequisite, so the files
are new) and the baseline tools/security/osv-baseline.txt (one line per accepted finding:
the OSV identifier and the package, `<id> <name>@<version>`; the file must exist, also
when it has no line). The level gate (the SpecMgrDemo semantics): a Critical or High
finding stops in each case (exit 1), also if the baseline has a line for it (a baseline line
of these levels is an error of the feature); a finding that is not in the baseline stops
(exit 1); a baseline line without a finding any more is a warning (exit 0); a tool failure
stops (exit 1 - fail closed). The level of a finding is the CVSS base score of the group
(max_severity: 9.0+ Critical, 7.0-8.9 High, 4.0-6.9 Medium, below 4.0 Low), the database
label raises it when it is higher; the report is written to a temporary file and NOT stored
in the repository (the repository keeps counts and finding identifiers only).

## Command

```text
just vuln-scan
```

The recipe runs the gate script `tools/gates/vuln_scan.py` with `uv run --frozen python`,
after the `sbom` prerequisite.

## Parameters

None through the recipe. The script accepts `--root DIR` (the tests use fixture trees).
The environment variable OSV_SCANNER_BIN names another scanner binary and skips the
download (the test seam).

## Exit codes

The deviation of the house 0/1/2 contract, pinned by REQ-002 (decision D23(c)): the gate
FAILS CLOSED and exits 1 in every failure mode - it never exits 2.

- 0: the level gate passed - no finding, or every finding is in the baseline and none is
  Critical or High (stale baseline lines warn; the baseline can be made smaller).
- 1: the gate stops - a Critical or High finding, a finding that is not in the baseline, or
  any failure mode: a tool failure, a missing input (the SBOM folder, the baseline file),
  a download with another checksum, an empty SBOM, a wrong or twice baseline line, a
  vulnerability that no group names. The messages on stderr say which stop it was.

## Findings and fix

The gate prints the findings with the level, the identifier, the package and the state
(baseline or NEW); it prints no advisory text. A Critical or High finding stops in each
case: fix or upgrade the dependency, or the stop stands. A new finding that is not
Critical or High: accept it with a baseline line `<OSV identifier> <package>@<version>` in
tools/security/osv-baseline.txt (an owner decision), or fix the dependency. A stale
baseline line (the warning): remove the line. A baseline line for a Critical or High
finding is an error of the feature: remove it (the baseline must have no line of these
levels).

## CI job mapping

The CI job `vuln-scan` runs `just vuln-scan` with a 20-minute timeout (the network:
api.osv.dev and the scanner download); the job id is the recipe name. The gate is opt-in
per D20: a consuming repository enables it in its own justfile and CI (recipe-only
adoption, no standard-level switch); the mandatory set stays offline and universal.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Updates

<!-- Newest entry first -- prepend new entries directly below this comment. -->

### 2026-12-29 08:29:54.927+00:00 - Created

The recipe TXT of the `vuln-scan` gate (feat-6, REQ-002): purpose, command, parameters, exit codes, finding interpretation and fix, CI job mapping.
