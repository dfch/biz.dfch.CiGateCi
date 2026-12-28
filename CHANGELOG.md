# Changelog

All notable changes to this repository and to the standard it defines are
documented here. The format follows Keep a Changelog; the versioning follows
Semantic Versioning. Every release tag `vX.Y.Z` publishes the marker manifest
(see `tools/gates/check_standard.py` and the adoption SOP).

## [Unreleased]

### Added

- The betterleaks secret scan (decision D15): the `secret-scan` gate runs betterleaks v2.0.3 in offline detection mode from a digest-pinned container (`--redact`, exit 1 on a finding, no provider verification); the image signature is verified with cosign at pin-set time and recorded in the CI tool versions TXT.
- The per-recipe documentation: one TXT under `docs/txt` per public `just` recipe (19 recipes, en/de/fr) and the CI Gate Catalog SET that indexes them, carrying the how-to-add-a-gate and the check-standard deviations/refresh flow.
- The generated READMEs: `README.md`, `README.de.md` and `README.fr.md` are byte-identical full copies of the README TXT variants, built by `make-readme` and enforced by the `check-readme` gate (decision D18).
- The DE and FR translations of every i18n-eligible SpecMgr document (the two SOPs, the CI tool versions TXT, the TSK handoff, the README TXT, the catalog SET and the 19 recipe TXTs).
- The `check-translation-drift` gate: structural drift and staleness of the document variants via the specmgr check_translation_drift (all pairs in one uvx process); a variant language the pinned specmgr has no heading table for is an informational skip that never counts toward `--strict`; WARN lines by default, `--strict` exits 1 (decisions D19, D21).
- The `check-translation-coverage` gate: every EN document has a variant in every mandated language (`tools/translation-languages.txt`) and no orphan variant exists in any language; pure git enumeration, no specmgr dependency; WARN lines by default, `--strict` exits 1 (decisions D19, D21).
- The `verify-tools` diagnostic recipe: the installed tool versions against `tools/versions.env` (a mismatch exits 1; a tool that is not installed is reported and skipped).

### Changed

- The `secret-scan` gate runs betterleaks v2.0.3 instead of the feature-frozen gitleaks: `BETTERLEAKS_IMAGE` replaces `GITLEAKS_IMAGE` in `tools/versions.env` and `check-pins` requires it. The estate briefly runs betterleaks v1 (LlmOps feat-135 via MegaLinter) and v2 side by side - expected, noted in the CI Gate Standard SOP.
- The standard manifest (`tools/standard-manifest.json`) is regenerated for the 1.1.0 release (`STANDARD_VERSION=1.1.0` in `tools/standard.env`); the `just release` recipe regenerates it again at tag time.

## [1.0.0] - 2026-12-27

### Added

- The CI gate standard: the `just` gate contract (one recipe per gate, one CI job per recipe, the job id is the gate name), the nine mandatory gates (`validate`, `commit-check`, `check-pins`, `check-sudo`, `check-workflows`, `workflow-scan`, `secret-scan`, `reuse-lint`, `check-standard`), the marker mechanism (`check-standard` plus the vendored manifest) and the CI workflow (11 jobs) with the composite setup action.
- The SpecMgr documents: the CI gate standard SOP, the CI tool versions TXT and the adoption SOP.
- The language packs: python, dotnet, java, js-ts and sql (plus the lua reference and the deferred cpp note).
- The `just release` recipe (owner-run) for publishing a standard version.
- Bootstrap: MIT license, REUSE annotations, README, the feat-1 plan.
