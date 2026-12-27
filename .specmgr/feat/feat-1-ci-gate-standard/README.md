---
created: '2026-12-27T14:10:03.423Z'
id: feat-1-ci-gate-standard
status: done
type: feat
updated: '2026-12-27T16:04:46.492Z'
version: 1.0.0
---

# Feature: CI Gate Standard and Self-Gating Skeleton

## Plan

### Overview

Define the in-house standard for CI gates and make this repository its own first adopter. The standard was derived by examining the three CI implementations that exist today: GraphMgr (`feat-25-ci-foundation`), SpecMgrDemo (`feat-5-foundation-monorepo-ci` and its follow-ups) and SpecMgr. Two of the three already agree on the contract (one `just` recipe per gate, one CI job per recipe, job id = gate name, gate scripts in the repo, `tools/versions.env` single source of truth, SHA-pinned actions, self-checking gates); they differ in pinning depth and hook mechanism. The standard takes the GraphMgr structure and the SpecMgrDemo checksum policy, and the pre-commit framework for hooks.

The repo is MIT-licensed, REUSE-compliant, a GitHub template repository, and it gates itself with the standard it defines: its own CI runs the mandatory gate set. Consuming repositories copy and adapt the skeleton; nothing at runtime couples them to this repo (no shared library, no reusable workflows, no submodules).

### Requirements

- REQ-001: Every adopting repository has a `justfile` at its root; every gate is one `just` recipe; every CI job runs exactly one `just <recipe>` and the job id is the gate name; running the recipe locally reproduces the CI gate.
- REQ-002: Gate logic lives in repository scripts under `tools/gates/`; the workflow YAML contains no gate logic.
- REQ-003: `tools/versions.env` is the single source of truth for tool versions; the `check-pins` gate fails when any place that repeats a version (workflow setup inputs, language manifests, lock files, containers) differs.
- REQ-004: Actions are pinned to full commit SHAs with a version comment; container images by tag and digest; downloaded binaries by checksum (the SpecMgrDemo policy), with a second place for each checksum compared by `check-pins`.
- REQ-005: The mandatory gate set runs in every adopting repository: `validate`, `commit-check`, `check-pins`, `check-sudo`, `check-workflows`, `workflow-scan`, `secret-scan`, `reuse-lint`, `check-standard`; plus `test-gates` where custom gates exist.
- REQ-006: The marker mechanism makes code drift detectable: every release tag publishes a per-file sha256 manifest of every copied file; a consuming repo vendors the manifest plus `tools/standard.env` (version and manifest pin) and a `tools/standard-deviations.txt` baseline; the blocking, offline `check-standard` gate fails on unlisted drift and warns on stale baseline entries.
- REQ-007: Language packs exist for python, dotnet, java, js-ts and sql; lua is a reference pack; cpp is a deferred note pointing at BydCanProtocol (CMake/PlatformIO; clang-format/clang-tidy/ctest when first needed).
- REQ-008: The standard, the tool version table and the adoption checklist are SpecMgr documents (SOP, TXT, SOP) in the sharded `docs/` layout, created through the SpecMgr MCP.
- REQ-009: Hooks use the pre-commit framework; local hooks call only `just` recipes and contain no gate logic; the commit-msg hook enforces Conventional Commits.
- REQ-010: This repository is gated by its own standard: its CI runs the mandatory gate set green, and a repository generated from the template can run the gates immediately.

### Acceptance Criteria

- [x] ACC-001: The repo's own CI runs the mandatory gate set; every job runs exactly one `just` recipe and the `check-workflows` gate passes on the workflow.
- [x] ACC-002: `check-pins` passes; every repeated version equals `tools/versions.env`.
- [x] ACC-003: `check-standard` passes on the repo's own tree, and `test-gates` shows it failing on a deliberately drifted copy and passing with the drift listed in the deviations baseline.
- [x] ACC-004: A scratch repository generated from the template lists the recipes with `just` and passes `check-pins` and `check-standard` without edits.
- [x] ACC-005: `reuse-lint` passes (MIT, SPDX headers or REUSE.toml annotations).
- [x] ACC-006: The SOP (standard), the TXT (version table) and the SOP (adoption) exist under `docs/` in the sharded layout and pass `specmgr lint`.
- [x] ACC-007: `packs/` holds the five language packs, the lua reference and the cpp deferred note, each with a README naming its tools and pins.
- [x] ACC-008: Release `v1.0.0` exists with the manifest attached as a release asset; issue #1 is closed; the SpecMgr migration issue exists (D3).

### Scope

#### Included

- The standard: the gate contract, the mandatory gate set, the pinning and security rules, the marker mechanism.
- The self-gating skeleton at the repo root (justfile, `tools/gates/`, CI, hooks, composite setup action).
- The language packs python, dotnet, java, js-ts, sql; the lua reference; the cpp deferred note.
- The SpecMgr documents: standard SOP, version-table TXT, adoption SOP; the decision log (D1-D13).
- The template-repo feature and the repo bootstrap (issue #1, license, REUSE).

#### Explicitly Out Of Scope

- Migration of existing repositories: SpecMgr (its own issue, D3), GraphMgr and SpecMgrDemo (their own migration features, D4 version alignment) each get a feature in their own repo.
- C++ and Lua implementations (D5: deferred until a repo first needs them).
- A shared runtime library, reusable workflows or submodules (D13).
- Branch-protection rulesets in the other repositories.
- Gate tooling for languages beyond the packs.

### Dependencies

#### Depends On

- None (greenfield). The SpecMgr MCP provides the document templates.

#### Blocks

- The SpecMgr migration feature (issue to be created there, D3).
- The GraphMgr and SpecMgrDemo migration features (D4).
- Every future repository that adopts the standard.

### Design Notes

Repository layout (the skeleton is at the repo root — decision D10 — so the template feature generates working gates directly and the manifest hashes the root paths):

```
biz.dfch.CiGateCi/                  MIT, SPDX headers, REUSE, template repo
├── README.md                       purpose, adoption pointer (root, non-SpecMgr)
├── LICENSE, LICENSES/MIT.txt, REUSE.toml, CHANGELOG.md
├── justfile                        canonical gate recipes — the repo gates itself
├── .pre-commit-config.yaml         pre-commit framework; local hooks call only just recipes
├── .github/
│   ├── workflows/ci.yml            one job per gate, job id = gate name
│   ├── actions/setup/action.yml    composite setup (uv + just, pinned)
│   └── zizmor.yml
├── tools/
│   ├── versions.env                pins of this repo's own tooling
│   ├── gates/                      canonical gate scripts + tests
│   ├── standard.env                STANDARD_VERSION, STANDARD_MANIFEST_SHA256
│   ├── standard-manifest.json      vendored manifest of the adopted version
│   ├── standard-deviations.txt     baseline of accepted deviations
│   └── release/                    manifest generation for tags
├── packs/
│   ├── python/  dotnet/  java/  js-ts/  sql/
│   ├── lua/                        reference only
│   └── cpp/                        deferred note (BydCanProtocol)
├── docs/                           SpecMgr MCP documents only (sharded, feat-116)
│   ├── sop/en/…                    CI gate standard SOP; adoption SOP
│   └── txt/en/…                    tool version table (TXT)
└── tests/                          gate tests with good/bad fixtures
```

Gate contract (REQ-001/REQ-002): a gate is a script that exits 0/non-zero and prints a diagnostic. That exit-code interface is what makes the standard language-agnostic — a C++, Lua or SQL tool fits without changing the contract. The gate scripts are written in Python (run with `uv run --frozen`) or bash, following GraphMgr's `scripts/gates/` and SpecMgrDemo's `tools/gates/`.

Marker mechanism (REQ-006, decisions D9/D11/D12): every release tag `vX.Y.Z` publishes `cigates-manifest-vX.Y.Z.json` — the per-file sha256 of every file an adopter copies (gate scripts, workflow template, setup action, pre-commit config, justfile fragments, pack scripts) — as an immutable GitHub release asset. A consuming repo vendors the manifest for the version it adopted, pins the manifest's sha256 in `tools/standard.env`, and lists accepted deviations in `tools/standard-deviations.txt`. `check-standard` (blocking, offline): verify the vendored manifest against its pin; recompute the local hashes; changed, missing or extra files are drift; drift not in the baseline fails, a baseline entry with no finding any more warns (the house level-gate semantics of the osv/gitleaks/zizmor gates). `refresh-standard <version>` (not a gate) fetches a new manifest, verifies it, shows the diff and updates files, `standard.env` and the manifest in one commit — the sanctioned way to accept a new standard version. Scope: machine files only. The SOP is free to copy and modify per project (D11); SOP drift is not tracked, code drift is (D12).

Why a manifest and not a package: a package's payload would be a version string, which says that you drifted but not where; the manifest gives file-level drift. It avoids publishing infrastructure for a package without code and keeps the gate offline. A small PyPI marker can be added later if the version should live in `uv.lock`.

Language packs (REQ-007): python (ruff check/format, pytest + coverage, via uv lock — from GraphMgr/SpecMgr); dotnet (`dotnet format --verify-no-changes`, build warnings-as-errors, `dotnet test`, architecture tests — from GraphMgr); java (wrapper build, test, coverage, mutation PIT, ArchUnit — from SpecMgrDemo); js-ts (frozen-lockfile install, `tsc --noEmit`, vitest, e2e — from SpecMgrDemo); sql (sqlfluff, sqlglot, squawk, pglast — from the feat-62 pg-sandbox toolset). Each pack is recipe fragments plus gate scripts plus a README naming its tools and pins; adopting repos copy the packs they need.

Branch model: the bootstrap commit lands on `main` (repo creation), then `dev` from `main`; feature work via `feat-N` branches and PRs to `dev`; worktrees in `../biz.dfch.CiGateCi.tree/feat-N` per house convention.

Version set to align at adoption (D4): just 1.60.0, uv 0.13.17, zizmor 1.33.1, pre-commit 4.7.0, gitleaks 8.30.1, actionlint 1.7.12, reuse 6.3.0, specmgr 0.40.0 (the current GraphMgr set).

### Related Decisions

- D1-D13, recorded under "Decisions Made" below (owner, 2026-12-27).
- GraphMgr `feat-25-ci-foundation` (REQ-004 to REQ-007): the just contract, check-pins, check-workflows, the composite setup action.
- SpecMgrDemo `feat-5-foundation-monorepo-ci` and follow-ups: the checksum policy, the level-gate baseline semantics, the `_gate` dispatcher.
- SpecMgr `feat-318`/`feat-240`: reuse lint and the corpus sweep (reference).

### Task List

#### Phase 100: Repository bootstrap

- [x] Task 100.100: Create the public repo `dfch/biz.dfch.CiGateCi`, enable the template-repo feature, create tracking issue #1.
- [x] Task 100.110: Add LICENSE (MIT), LICENSES/MIT.txt, REUSE.toml, README.md, .gitignore, CHANGELOG.md with SPDX headers/annotations.
- [x] Task 100.120: Write this feature document from the SpecMgr template, validate it, commit and push to `main`, create `dev`.

#### Phase 110: Self-adoption of the standard

- [x] Task 110.100: `tools/versions.env` with the pinned set (D4).
- [x] Task 110.110: `justfile` with one recipe per gate (mandatory set plus `test-gates`), `set shell := ["bash", "-euo", "pipefail", "-c"]`.
- [x] Task 110.120: `tools/gates/` — extract and adapt `validate`, `commit-check`, `check-pins`, `check-sudo`, `check-workflows`, `workflow-scan`, `secret-scan`, `reuse-lint` from GraphMgr `scripts/gates/` and SpecMgrDemo `tools/gates/`.
- [x] Task 110.130: `tools/gates/check_standard.py` — the marker drift gate (manifest pin, file comparison, deviations baseline, offline).
- [x] Task 110.140: `tests/` — gate tests with good/bad fixtures for every custom gate (`test-gates`).
- [x] Task 110.150: `tools/standard.env`, `tools/standard-manifest.json`, `tools/standard-deviations.txt` for the repo's own tree.

#### Phase 120: CI and hooks

- [x] Task 120.100: `.github/actions/setup/action.yml` composite (uv + just pinned, GraphMgr pattern).
- [x] Task 120.110: `.github/workflows/ci.yml` — one job per gate, SHA-pinned checkout, `contents: read`, `persist-credentials: false`, per-job timeouts, concurrency group.
- [x] Task 120.120: `.pre-commit-config.yaml` — local `language: system` hooks calling only `just` recipes; commit-msg Conventional Commits (REQ-009).
- [x] Task 120.130: `.github/zizmor.yml`; required checks in the ruleset (owner step, documented).
- [x] Task 120.140: Dogfood loop — run every job locally, iterate until the repo's own CI is green (ACC-001).

#### Phase 130: SpecMgr documents

- [x] Task 130.100: SOP "CI gate standard" (`docs/sop/en/…`) from `get_sop_template`: contract, gate catalog, pinning and security rules.
- [x] Task 130.110: TXT tool version table (`docs/txt/en/…`) from `get_txt_template`.
- [x] Task 130.120: SOP adoption checklist (`docs/sop/en/…`): new repo (template) and existing repo (migration checklist).
- [x] Task 130.130: Validate all documents with `specmgr lint`; cross-references.

#### Phase 140: Language packs

- [x] Task 140.100: `packs/python`, `packs/dotnet`, `packs/java`, `packs/js-ts` extracted from GraphMgr/SpecMgrDemo; `packs/sql` from the feat-62 toolset.
- [x] Task 140.110: `packs/lua` reference (stylua/luacheck/busted).
- [x] Task 140.120: `packs/cpp` deferred note (BydCanProtocol).
- [x] Task 140.130: Each pack README names its tools, pins and adoption steps (ACC-007).

#### Phase 150: Marker mechanism and release

- [x] Task 150.100: `tools/release/make-manifest.py` — per-file sha256 manifest of every copied file.
- [x] Task 150.110: Release workflow: on tag `vX.Y.Z`, generate the manifest and attach it to the GitHub release; update CHANGELOG.
- [ ] Task 150.120: `refresh-standard` recipe (fetch, verify, diff, one-commit update; not a gate).
- [x] Task 150.130: Release `v1.0.0` with the manifest asset; `check-standard` self-check green (ACC-003, ACC-008).

#### Phase 160: Handover

- [x] Task 160.100: Create the SpecMgr migration issue in `dfch/biz.dfch.SpecMgr` referencing this repo and the adoption SOP (D3).
- [x] Task 160.110: Verify the template: generate a scratch repo from it, run the gates (ACC-004); finalise the README adoption section.

#### Phase 900: Close-out

- [x] Task 900.100: Review the feature against the acceptance criteria, close issue #1, set status `done`.

## Progress

### Current Status

**As of 2026-12-27**: feat-1 complete - released as v1.0.0 and handed over. The standard is built (nine gates, the marker, the CI), documented (three SpecMgr documents), packaged (seven language packs) and published: the tag `v1.0.0` and the GitHub release (with the marker manifest) are live, `main` and `dev` carry the skeleton, and a fresh clone at the tag passes `check-pins` and `check-standard` (ACC-004). The SpecMgr migration issue is filed (dfch/biz.dfch.SpecMgr#348, decision D3). One follow-up remains: `refresh-standard` (task 150.120, the consuming-side manifest refresh) is deferred to the first adopting repository. Issue #1 is closed; the feature status is `done`.

### Blockers

- None.

### Updates

<!-- Newest entry first -- prepend new entries directly below this comment. -->

#### 2026-12-27T16:04:46.492Z - Released v1.0.0 and closed out (phases 150, 160, 900)

The release mechanism is a `just release` recipe (decision D14), the marker is at 1.0.0, and `v1.0.0` is tagged and published with the manifest attached. `main` and `dev` carry the standard (PR #2 merged); a fresh clone at the tag lists the recipes and passes `check-pins` and `check-standard` (ACC-004). The SpecMgr migration issue is filed (dfch/biz.dfch.SpecMgr#348, D3). Task 150.120 (`refresh-standard`, the consuming-side manifest refresh) is deferred to the first adopting repository - it is speculative and untestable in CiGateCi, which generates its own manifest. All acceptance criteria are met; issue #1 is closed.

#### 2026-12-27T15:53:43.921Z - Phase 140: the language packs

`packs/` holds python, dotnet, java, js-ts and sql (extracted from GraphMgr, SpecMgrDemo and the feat-62 pg-sandbox toolset), the lua reference and the cpp deferred note (BydCanProtocol), each with a README naming its tools, pins, gate recipe fragments and adoption steps - ACC-007 is met. The packs are templates the adopting repos copy; the core gates stay language agnostic. Phase 150 (the marker release machinery and v1.0.0) is next.

#### 2026-12-27T15:52:18.205Z - Phase 130: the standard is written down as SpecMgr documents

Three documents under `docs/` (sharded layout), all passing `specmgr lint`: the SOP 'CI Gate Standard' (5a8470d9), the TXT 'CI Tool Versions' (7818b7e6, the aligned set of D4) and the SOP 'Adopting the CI Gate Standard' (acf6bf2c, cross-referencing the standard SOP). Note for the future: a `FEAT <slug>` reference under `### Other Artifacts` does not pass the field validator; the typed `### Sops` sub-section with `- SOP <uuid>: <title>` is the form that validates. Phase 140 (language packs) is next.

#### 2026-12-27T15:43:22.545Z - Phase 120 verified: the CI run is green on GitHub

Draft PR #2 (feat-1 -> dev) ran `.github/workflows/ci.yml` (run 52131957989): all 11 jobs passed. The setup action installed the pinned uv and just, every job ran its single `just` recipe green, and check-workflows / check-pins / workflow-scan passed on the workflow itself. ACC-001 is met and task 120.140 is closed; ACC-002, ACC-003 and ACC-005 are demonstrated by the green gates and the 23 tests. The ruleset (required checks) is an owner step. Phase 130 (the SpecMgr docs) is next.

#### 2026-12-27T15:35:03.014Z - Phase 120: CI workflow, setup action and zizmor config

`.github/workflows/ci.yml` (11 jobs, one `just` recipe each), `.github/actions/setup` (pinned uv + just) and `.github/zizmor.yml` (the self-repository audit disabled, as GraphMgr) are in place and verified by their own gates: check-workflows (0 shape problems, actionlint exit 0), check-pins (0 fail) and workflow-scan (no findings). The ruleset (required checks) is an owner step; task 120.140 (the GitHub CI run green) awaits the push.

#### 2026-12-27T15:33:30.156Z - Phase 110: the standard is self-adopted

All nine gates written (CiGateCi's own MIT code following the GraphMgr structure and the SpecMgrDemo checksum policy, decision D1) and passing locally; `uv.lock` generated; ruff clean; the 13-file marker manifest vendored and pinned in `tools/standard.env`; and 23 gate tests green, including the check-standard good/bad/deviation/stale cases of ACC-003. The justfile's `_gate` dispatcher names the writing task for any gate still missing. Phase 120 (CI workflow, setup action, pre-commit hooks, ruleset) is next.

#### 2026-12-27T14:10:03.423Z - Created

Bootstrap: repo created (public, template), issue #1, license/REUSE/README, and this feature document absorbing the agreed plan (`/home/user/.opencode/plan/biz-dfch-cigategci-bootstrap.md`). Phases 110-900 hold the build-out.

### Decisions Made

<!-- Newest entry first -- prepend new entries directly below this comment. -->

#### 2026-12-27T16:04:46.492Z - D14: The release is a recipe, not a workflow

The plan called for a tag-triggered release workflow, but a release needs `contents: write` (to create the release) while the standard's own `check-workflows` gate holds every CI workflow to `contents: read`. Rather than weaken the gate for one workflow, the release is an owner-run `just release <version>` recipe (regenerate the manifest, verify, commit, tag, `gh release create`), consistent with the ruleset being an owner step. v1.0.0 was published this way.

#### 2026-12-27T14:10:03.423Z - D13: No shared runtime library

Adopters copy and adapt the skeleton; no shared composite actions, reusable workflows or submodules. The repos stay self-contained with per-repo SHA pinning, which is also what the zizmor posture wants.

#### 2026-12-27T14:10:03.423Z - D12: Drift is the consuming repo's responsibility

The consuming repo owns drift (its deviations baseline is its recorded decision); this repo's job is to make drift detectable: stable file layout, immutable tagged manifests, a CHANGELOG per version.

#### 2026-12-27T14:10:03.423Z - D11: SOP and skeleton in the same repo

A project takes the SOP as-is or copies and modifies it. The manifest covers machine files only; SOP drift is not tracked, code drift is.

#### 2026-12-27T14:10:03.423Z - D10: Skeleton at the repo root, template repo

The repo is its own first adopter; GitHub's template feature generates working gates directly; the manifest hashes the root paths. A template-generated repo also carries `docs/` and this feature README, which is a benefit: the project gets the SOP to adapt in place.

#### 2026-12-27T14:10:03.423Z - D9: Marker = vendored manifest + deviations baseline

Every release tag publishes a per-file sha256 manifest (immutable release asset); consuming repos vendor it with a pin in `tools/standard.env` and a `standard-deviations.txt` baseline; `check-standard` is blocking and offline, with the house level-gate semantics. Rejected: a registry package (a version string says you drifted, not where) and submodules (runtime coupling).

#### 2026-12-27T14:10:03.423Z - D8: Version table = SpecMgr TXT; standard and adoption = SOP

`docs/` is the SpecMgr MCP folder (sharded layout per feat-116); non-SpecMgr documents stay in root folders.

#### 2026-12-27T14:10:03.423Z - D7: docs/ holds SpecMgr documents only

Default SpecMgr MCP folder; SOPs and other SpecMgr documents go there, other documents in repo root folders.

#### 2026-12-27T14:10:03.423Z - D6: Repo biz.dfch.CiGateCi, public, MIT

SPDX headers and REUSE compliance from day one, as in the other projects.

#### 2026-12-27T14:10:03.423Z - D5: C++ pack deferred

No current repo has C++ CI. BydCanProtocol (CMake/PlatformIO, `.clangd`) is the reference; the pack lands when a repo first needs it.

#### 2026-12-27T14:10:03.423Z - D4: Align tool versions at adoption

Recommended set (the current GraphMgr set): just 1.60.0, uv 0.13.17, zizmor 1.33.1. SpecMgrDemo updates its checksums at its migration.

#### 2026-12-27T14:10:03.423Z - D3: GH issue for the SpecMgr migration

Created in `dfch/biz.dfch.SpecMgr` before its feature, per house convention (issue number drives the feat folder); it references this repo.

#### 2026-12-27T14:10:03.423Z - D2: pre-commit framework for hooks

Local `language: system` hooks call only `just` recipes; hooks carry no gate logic. The SpecMgrDemo `core.hooksPath` approach is not the standard.

#### 2026-12-27T14:10:03.423Z - D1: GraphMgr structure + SpecMgrDemo checksum policy

The contract, gate scripts and composite setup from GraphMgr `feat-25`; the checksum pinning depth and level-gate baseline semantics from SpecMgrDemo `feat-5`.

### Related PRs / Commits

- Tracking issue #1 (this repository).
- Bootstrap commit: the first commit on `main` (carries this document).

### More Information

- The examination this standard is based on: GraphMgr `feat-25-ci-foundation`, SpecMgrDemo `feat-5-foundation-monorepo-ci` (plus feat-6/7/8/9/50), SpecMgr `feat-318`/`feat-240`, all examined 2026-12-27.
- Bootstrap plan file: `/home/user/.opencode/plan/biz-dfch-cigategci-bootstrap.md` (absorbed into this document; no ongoing value once this feature ships).