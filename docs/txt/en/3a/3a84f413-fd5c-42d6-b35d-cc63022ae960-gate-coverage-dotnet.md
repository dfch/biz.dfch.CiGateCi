---
classification: null
created: '2026-12-29T09:30:42.739+01:00'
id: 3a84f413-fd5c-42d6-b35d-cc63022ae960
status: draft
type: txt
updated: '2026-12-29T09:30:42.739+01:00'
version: 1.0.0
---

# Gate coverage-dotnet

Purpose: the coverage report of the dotnet pack with coverlet, REPORT-FIRST (feat-6-gate-
improvement-1-2-0, task 150.100; REQ-008; the SpecMgrDemo report-first model,
packs/dotnet/README.md). The gate detects the dotnet projects at the root of the repository
(the dead-code detection markers): the solutions (*.sln, *.slnx), else the projects
(*.csproj). A repository without a marker has no dotnet project; the gate passes with an
informational line (the dead-code "no language" pattern). For every anchor it runs the
locked restore (`dotnet restore --locked-mode <anchor>`; the lock file packages.lock.json
is committed - the GraphMgr model), then the tests with the coverlet collector: `dotnet
test <anchor> -c Release --no-restore --collect:XPlat Code Coverage`. The test projects
carry coverlet.collector (the SDK templates wire it by default; the version is the one of
the repository - the dotnet pack pins its NuGet references in the csproj). The suite must
be green: a red suite stops the gate (exit 1). It makes the report (the deliverable): the
coverage.cobertura.xml files under TestResults/ (the collector output; the consuming
repository keeps the folder out of git) and prints the line coverage of every report and
the aggregate.

REPORT-FIRST (the plan, REQ-008): no threshold at adoption. A consuming repository sets
the threshold from its measured baseline: one line `dotnet <percent>` in
tools/coverage/thresholds.txt; with a threshold the gate fails (exit 1) when the measured
line coverage is below it. Without a line the gate makes the report and passes.

## Command

```text
just coverage-dotnet
```

The recipe starts the gate script `tools/gates/coverage_dotnet.py` with `uv run --frozen
python`.

## Parameters

None through the recipe. The script accepts `--root DIR` (the tests use fixture trees and
runtime-built scratch repos).

## Exit codes

The house contract 0/1/2.

- 0: the report is made (the suite is green; the threshold is met or no threshold is set -
  report-first at adoption).
- 1: a finding - the suite is red or the coverage is below the configured threshold.
- 2: an operational error - dotnet missing, a failed locked restore, no coverage report
  made, a wrong thresholds file.

## Findings and fix

A red suite: fix the failing tests. A coverage below the threshold: raise the coverage or
lower the threshold line in tools/coverage/thresholds.txt (an owner decision, set from the
measured baseline). Without a threshold line the gate only reports.

## CI job mapping

The CI job `coverage-dotnet` runs `just coverage-dotnet` with a 15-minute timeout; the
job id is the recipe name. The job belongs to ci.yml; it passes vacuously in a repository
without a dotnet project.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Updates

<!-- Newest entry first -- prepend new entries directly below this comment. -->

### 2026-12-29 08:29:54.927+00:00 - Created

The recipe TXT of the `coverage-dotnet` gate (feat-6, REQ-008): purpose, command, parameters, exit codes, finding interpretation and fix, CI job mapping.
