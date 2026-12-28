---
classification: null
created: '2026-12-27T20:30:37.551+01:00'
id: 45ec586c-36ab-4c44-b2cb-dc7d79ba5bd7
status: draft
type: set
updated: '2026-12-28T06:34:13.109+01:00'
version: 1.1.0
---

# CI Gate Catalog

## Description

The catalog indexes every public just recipe of biz.dfch.CiGateCi (feat-4, REQ-002 and
REQ-003): one recipe TXT per recipe, listed in the Items below in justfile order. Each
recipe TXT carries the purpose of the recipe, its exact command as run from the repository
root, its parameters, its exit codes under the gate contract (0 pass, 1 findings, 2 cannot
decide, with the per-recipe deviations), the interpretation of its findings and the fix,
and its CI job mapping. Every recipe added later gets a TXT here too.

The documents the catalog leans on are cited in "Related documents" below (typed
references): the recommended tool version table, the standard itself and the adoption
checklist.

### How to add a gate

The house pattern, following the CI Gate Standard SOP:

1. The gate script in `tools/gates/`, following `_lib.py`: the shared exit-code contract
   (0 pass, 1 at least one finding, 2 the gate cannot decide), GateError for the cannot-
   decide path, and the run/uvx helpers; a `--root DIR` seam when the gate is testable
   against fixture trees.
2. The justfile recipe: one recipe per gate, the recipe name is the gate name; CI jobs run
   exactly `just <recipe>` with the job id equal to the recipe.
3. The CI job in `.github/workflows/ci.yml`: checkout with persist-credentials false
   (fetch-depth 0 where the gate reads the history), the setup action, one run step.
4. The tests with good and bad fixtures under `tests/`: each own gate passes on good and
   fails on bad (the test-gates recipe proves it).
5. The recipe TXT in en/de/fr under `docs/txt/` (the Items below carry the en TXT; the
   variants share its id), and the catalog entry here.
6. The manifest regeneration when a manifest-covered file changed (`just make-manifest
   --write`, the printed sha256 into `tools/standard.env`), so check-standard stays green
   at the phase boundary.

### The check-standard deviations and refresh flow

The marker flow of a consuming repository (feat-1, REQ-006): the vendored manifest
`tools/standard-manifest.json` is pinned by sha256 in `tools/standard.env`
(STANDARD_MANIFEST_SHA256); accepted deviations from the vendored manifest are listed one
per line in `tools/standard-deviations.txt` - a drifted file listed there warns instead of
failing, and a listed file without drift any more is a stale-deviation warning (remove it).
To refresh after a standard change: `just make-manifest --write` regenerates the manifest
and prints the new STANDARD_MANIFEST_SHA256 - put it into `tools/standard.env`; at tag time
the `just release <version>` recipe repeats the regeneration, pins the manifest, commits,
tags and creates the GitHub release with the manifest asset.

### Related documents

- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions
- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- SOP acf6bf2c-3863-4884-b951-fc65b509c10d: Adopting the CI Gate Standard

## Items

- TXT ac9a5292-77b4-4078-b414-d7527ca3072a: Recipe default
- TXT 8d569ccd-0d92-4e1e-87f4-5857e51d357a: Gate validate
- TXT 65ba0fb9-4d13-48a8-befd-b160b7f69139: Gate commit-check
- TXT 7a2f8b1d-e22b-4a37-bb31-874d4ecb3157: Gate check-pins
- TXT 2eff1f9b-f17c-4195-904f-32a51edd9ba8: Gate check-sudo
- TXT 122b6622-e21e-43a9-ac42-2814912da75a: Gate check-workflows
- TXT e8a902ed-d76d-4f79-aa4a-5904e8ccbd3e: Gate workflow-scan
- TXT 156c507d-dc17-4b0c-aca4-f9bac9786d2b: Gate secret-scan
- TXT 9fdd05c8-1c77-45a6-84b4-18f1f4a41198: Gate reuse-lint
- TXT a94845e1-355c-4968-afb1-070a6a4e263a: Gate check-standard
- TXT 10c22903-2e00-4a76-858f-6311a6dd61f1: Gate check-translation-drift
- TXT b890f876-3b8c-4bb8-a4fd-4a1718f68f89: Gate check-translation-coverage
- TXT 1dd12723-58d7-48e3-85f7-769f0467b883: Recipe verify-tools
- TXT 2bc46cec-a7b8-424e-acb2-5b143bbff76c: Gate check-readme
- TXT fa584463-c850-4c8f-98cb-20941c5730db: Recipe lint-python
- TXT ccb455aa-1259-47c6-9bd0-533c6ca89126: Recipe test-gates
- TXT 8d14531a-1802-42de-a6b3-f88d11bac171: Recipe make-manifest
- TXT fea671ae-d6fe-4308-b01a-ee3470f8d060: Recipe make-readme
- TXT 3d71192e-ee2c-413d-85d9-82e752af4df9: Recipe release
