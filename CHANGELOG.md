# Changelog

All notable changes to this repository and to the standard it defines are
documented here. The format follows Keep a Changelog; the versioning follows
Semantic Versioning. Every release tag `vX.Y.Z` publishes the marker manifest
(see `tools/gates/check_standard.py` and the adoption SOP).

## [Unreleased]

## [1.0.0] - 2026-12-27

### Added

- The CI gate standard: the `just` gate contract (one recipe per gate, one CI job per recipe, the job id is the gate name), the nine mandatory gates (`validate`, `commit-check`, `check-pins`, `check-sudo`, `check-workflows`, `workflow-scan`, `secret-scan`, `reuse-lint`, `check-standard`), the marker mechanism (`check-standard` plus the vendored manifest) and the CI workflow (11 jobs) with the composite setup action.
- The SpecMgr documents: the CI gate standard SOP, the CI tool versions TXT and the adoption SOP.
- The language packs: python, dotnet, java, js-ts and sql (plus the lua reference and the deferred cpp note).
- The `just release` recipe (owner-run) for publishing a standard version.
- Bootstrap: MIT license, REUSE annotations, README, the feat-1 plan.
