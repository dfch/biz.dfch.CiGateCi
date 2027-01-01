---
classification: null
created: '2026-12-29T09:30:42.539+01:00'
id: 93db0157-8a50-4091-aa46-53e11e9e4b16
status: draft
type: txt
updated: '2026-12-29T21:59:07.027+01:00'
version: 1.0.0
---

# Gate coverage-python

Purpose: the coverage report of the python pack, REPORT-FIRST (feat-6-gate-improvement-1-2-0,
task 150.100; REQ-008; the SpecMgrDemo report-first model, packs/python/README.md). The
gate detects the python project at the root of the repository (the dead-code detection
markers): pyproject.toml or uv.lock. A repository without a marker has no python project;
the gate passes with an informational line (the dead-code "no language" pattern). It runs
the repository's pytest suite under coverage.py (COVERAGE_VERSION of tools/versions.env,
the pinned version: the gate runs `uv run --frozen --with coverage==<version>` in the
project environment (a pinned tool version run by uv - NOT uvx: the vulture pattern pins
a uvx invocation), so the repository's own locked pytest runs under it). The suite
must be green: a red suite stops the gate (exit 1). It makes the report (the deliverable):
build/coverage/coverage.json (the numbers the threshold reads), build/coverage/html/ (the
HTML report) and the terminal numbers on the console.

REPORT-FIRST (the plan, REQ-008): no threshold at adoption. A consuming repository sets
the threshold from its measured baseline: one line `<pack> <percent>` in
tools/coverage/thresholds.txt; with a threshold the gate fails (exit 1) when the measured
line coverage is below it. Without a line the gate makes the report and passes.

## Command

```text
just coverage-python
```

The recipe starts the gate script `tools/gates/coverage_python.py` with `uv run --frozen
python`.

## Parameters

None through the recipe. The script accepts `--root DIR` (the tests use fixture trees and
runtime-built scratch repos).

## Exit codes

The house contract 0/1/2.

- 0: the report is made (the suite is green; the threshold is met or no threshold is set -
  report-first at adoption).
- 1: a finding - the suite is red or the coverage is below the configured threshold.
- 2: an operational error - pytest missing, coverage.py missing, the report not made, a
  wrong thresholds file.

## Findings and fix

A red suite: fix the failing tests. A coverage below the threshold: raise the coverage or
lower the threshold line in tools/coverage/thresholds.txt (an owner decision, set from the
measured baseline). Without a threshold line the gate only reports.

## CI job mapping

The CI job `coverage-python` runs `just coverage-python` with a 20-minute timeout; the
job id is the recipe name. The job belongs to ci.yml; this repository carries pyproject.toml,
the gate runs here.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Updates

<!-- Newest entry first -- prepend new entries directly below this comment. -->

### 2026-12-29 20:58:59.745+00:00 - The coverage.py mechanism stated precisely

The purpose text said "the vulture pattern: the gate runs `uv run --with`" (feat-6
re-review fix round, item 2 - completing the D34 sweep): the gate runs
`uv run --frozen --with coverage==<version>` in the project environment - a pinned tool
version run by uv, NOT uvx (the vulture pattern pins a uvx invocation). The versions.env
comment, the coverage_python.py docstring and print, the check_pins.py comment, the CI
Tool Versions TXT and the python pack README state the mechanism precisely (decision D34,
completed in this round).

### 2026-12-29 08:29:54.927+00:00 - Created

The recipe TXT of the `coverage-python` gate (feat-6, REQ-008): purpose, command, parameters, exit codes, finding interpretation and fix, CI job mapping.
