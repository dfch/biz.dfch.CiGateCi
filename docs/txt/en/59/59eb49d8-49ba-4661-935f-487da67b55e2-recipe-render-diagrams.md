---
classification: null
created: '2026-12-29T09:30:21.548+01:00'
id: 59eb49d8-49ba-4661-935f-487da67b55e2
status: draft
type: txt
updated: '2026-12-29T09:30:21.548+01:00'
version: 1.0.0
---

# Recipe render-diagrams

Purpose: the builder of the diagrams gate (feat-6-gate-improvement-1-2-0, task 140.100;
REQ-005; the GraphMgr and SpecVwr precedent): `just render-diagrams` runs the gate script
`tools/gates/diagrams.py` with `--render` - it renders every diagrams/**/*.puml offline
in the digest-pinned PlantUML container (PLANTUML_IMAGE of tools/versions.env) again,
writes the SVGs and removes the orphaned SVGs (a committed SVG without a .puml source). It
is NOT a gate and has no CI job of its own: it changes the working tree; the diagrams gate
compares the committed bytes with the render (the gate never changes a file).

## Command

```text
just render-diagrams
```

The recipe runs the builder `tools/gates/diagrams.py --render` with `uv run --frozen
python`.

## Parameters

None through the recipe. The script accepts `--root DIR` (the tests use fixture trees and
runtime-built scratch repos).

## Exit codes

- 0: the SVGs are written and the orphaned SVGs removed (or the repository has no
  diagrams - the builder has nothing to do).
- 1: not used - the builder has no findings state.
- 2: an operational error - the pin missing, Docker missing, a render failed.

## Findings and fix

The builder reports what it did (the rendered and removed files). After it: commit the
SVGs and re-run `just diagrams` - the gate must pass (it compares the committed bytes with
the render).

## CI job mapping

No CI job of its own - the builder of the diagrams gate (the GraphMgr and SpecVwr
precedent: one script, the --render flag; the gate and the builder share one code path).

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Updates

<!-- Newest entry first -- prepend new entries directly below this comment. -->

### 2026-12-29 08:29:54.927+00:00 - Created

The recipe TXT of the `render-diagrams` builder (feat-6, REQ-005): purpose, command, parameters, exit codes, finding interpretation and fix, CI job mapping.
