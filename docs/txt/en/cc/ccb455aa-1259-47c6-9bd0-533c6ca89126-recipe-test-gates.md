---
classification: null
created: '2026-12-27T20:30:27.544+01:00'
id: ccb455aa-1259-47c6-9bd0-533c6ca89126
status: draft
type: txt
updated: '2026-12-27T20:30:27.544+01:00'
version: 1.0.0
---

# Recipe test-gates

Purpose: the gate suite - each own gate passes on good and fails on bad examples (pytest
over tests/, with the fixture trees under tests/fixtures/), so a broken gate fails the
repository that owns it. The suite also carries the wrapper tests and the scratch-repo
tests; the Docker and uvx probes skip when their tool is absent, which keeps the offline
suite intact.

## Command

```text
just test-gates
```

## Parameters

None - the recipe runs the fixed pytest invocation (`uv run --frozen pytest`); pytest
arguments are not forwarded.

## Exit codes

- 0: every test passes.
- 1: at least one test fails (pytest's own exit code).
- Non-zero also when the locked environment cannot start (an operational failure of uv/pytest).

## Findings and fix

The failing test names the gate behaviour that broke: fix the gate script (or the fixture
the test drives) and re-run `just test-gates`. A test that fails on one machine but not on
another points at a probe that behaves differently outside Docker or uvx - check the skip
markers before changing the test.

## CI job mapping

The CI job `test-gates` runs `just test-gates` with a 20-minute timeout; the job id is the
recipe name. The SOP names the job for the repositories that carry custom gates (Step 5).

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard

## Updates

<!-- Newest entry first -- prepend new entries directly below this comment. -->

### 2026-12-27 19:31:00.000+00:00 - Created

The recipe TXT of the `test-gates` recipe (feat-4, REQ-002): purpose, command, parameters,
exit codes, finding interpretation and fix, CI job mapping.
