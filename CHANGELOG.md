# Changelog

All notable changes to this repository and to the standard it defines are
documented here. The format follows Keep a Changelog; the versioning follows
Semantic Versioning. Every release tag `vX.Y.Z` publishes the marker manifest
(see `tools/gates/check_standard.py` and the adoption SOP).

## [Unreleased]

## [1.2.1] - 2027-01-01

### Changed

- The `release` recipe is split so that tags come only from `main`: `just release-prepare <version>` runs on a `release/*` branch (regenerate the manifest, pin it in `tools/standard.env`, run check-standard, commit `chore(release): vX`; it refuses another branch, a dirty tree, an existing tag or an already prepared version), and `just release-publish <version>` runs on `main` after the release pull request is merged (it refuses another branch, a dirty tree, a `main` that is not at origin/main, a STANDARD_VERSION mismatch or an existing tag; it tags, pushes the tag and creates the GitHub release with `--verify-tag`). The release-prepare TXT (formerly the release TXT, the file renamed to `recipe-release-prepare.md`) and the new release-publish TXT, the catalog SET, the make-manifest TXT and the README status describe the flow in en/de/fr.

- The specmgr pin `SPECMGR_VERSION` moves from 0.40.0 to 0.42.0 (`tools/versions.env`, the tool-versions and verify-tools documentation in en/de/fr). specmgr 0.42.0 ships the ss spelling in its de heading table (dfch/biz.dfch.SpecMgr issue #349) and drops the sharp-s key; the `validate` and `check-translation-drift` gates need 0.42.0 to parse the de SOPs.

### Fixed

- The German documentation uses the ss spelling throughout: the two de SOP headings read "Sicherheit und Vorsichtsmassnahmen" (feat-6 task 900.120), and the sharp-s words that the v1.2.0 translations reintroduced (gemäss, ausser, Mass, standardmässig, schliesst, ausserhalb) are switched to ss; `README.de.md` is rebuilt.

## [1.2.0] - 2026-12-29

### Added

- The supply-chain trio (issue #6; decisions D20, D22, D23): the `sbom` recipe makes the CycloneDX SBOMs of the repository into `build/sbom/*.cdx.json` (the python and js-ts packs via cdxgen, the java pack via the cyclonedx-maven-plugin); the opt-in `vuln-scan` gate runs OSV-Scanner over the SBOM against api.osv.dev with the SpecMgrDemo baseline level gate (a Critical or High finding stops in each case, a finding that is not in the baseline stops, a stale baseline line warns; the baseline `tools/security/osv-baseline.txt` ships empty; the gate fails closed - exit 1 in every failure mode); the optional `license-check` gate compares the SBOM licences against `tools/license/permitted-licenses.txt` and folds in the NOTICE and license-attribution check (the SpecMgr model). The mandatory set stays offline and universal.
- The `dead-code` gate (decision D24): one recipe and one CI job; it detects the languages of the consuming repository and runs the configured per-pack tool (python: vulture, dotnet: roe dead-code, java: the PMD unusedcode ruleset, js-ts: knip, lua: luacheck; SQL is reported as deferred - no viable tooling); blocking by default (exit 1 on a finding, no WARN mode), a finding is removed only through explicit per-pack configuration (the whitelist/suppression surfaces of the packs).
- The `diagrams` gate and the `render-diagrams` builder (decision D25): the gate renders `diagrams/**/*.puml` offline in the digest-pinned PlantUML container (`PLANTUML_IMAGE`), compares the result with the committed SVGs and fails on a stale or an orphaned SVG; a repository without diagrams passes; the builder stays a builder, not a gate (the GraphMgr and SpecVwr precedent).
- The `check-branch-flow` gate (decision D25): a pull request into `main` must come from a `release/*` branch of the repository; the `pull_request_target` CI job (`branch-flow.yml`) fails closed without the event context or `GITHUB_TOKEN` and passes for other events and for a local run (the GraphMgr precedent).
- The per-pack build, format and test gates for the dotnet, java and js-ts packs (decision D25): `format-dotnet`, `build-dotnet`, `test-dotnet`, `format-java`, `build-java`, `test-java`, `format-js-ts`, `build-js-ts`, `test-js-ts` (the GraphMgr dotnet trio as the model); each gate detects the projects of its pack and passes vacuously when the pack has none; python stays on `lint-python` and `test-gates`.
- The report-first coverage gates (decision D26): `coverage-python` (coverage.py), `coverage-java` (JaCoCo), `coverage-js-ts` (the Vitest v8 provider) and `coverage-dotnet` (coverlet) - no threshold at adoption, the report is the deliverable; a consuming repository sets the threshold from its measured baseline in `tools/coverage/thresholds.txt`.
- The opt-in property-test recipes (`property-test-java` with jqwik, `property-test-js-ts` with fast-check) and the mutation-test recipes (`mutation-java` with PIT, `mutation-js-ts` with Stryker) (decision D26): nightly or manual cadence, not a per-PR gate; no CI job of their own.
- The `breaking-changes` gate (decision D26): oasdiff compares the OpenAPI contract (`contracts/openapi.yaml`) with the merge base of the target branch, carrying the SpecMgrDemo policy in full (the severity-levels file, the ignore file, the version-bump rule); it runs only where a repository carries a contract.
- The v1.2.0 documentation (decision D28): the 75 new recipe TXTs (the 25 new public recipes, one TXT per recipe, in en/de/fr), the CI Gate Catalog SET at 44 Items, the README TXT quickstart paragraph of the v1.2.0 additions and the REUSE annotation scope rule in the reuse-lint documentation.
- The 17 new pins in `tools/versions.env` (decisions D23, D24, D25, D26): CDXGEN_VERSION, CYCLONEDX_MAVEN_PLUGIN_VERSION, OSV_SCANNER_VERSION/OSV_SCANNER_SHA256, VULTURE_VERSION, ROE_VERSION, PMD_VERSION/PMD_SHA256, KNIP_VERSION, LUACHECK_VERSION/LUACHECK_SHA256, PLANTUML_IMAGE, OASDIFF_VERSION/OASDIFF_SHA256, COVERAGE_VERSION, JACOCO_VERSION, PIT_VERSION.
- The CI jobs of the v1.2.0 gates: 34 in total, 33 in `ci.yml` and 1 in the new `branch-flow.yml`.

### Changed

- `check-pins` now requires 26 keys: every pin of the v1.2.0 tool set is a required key of `tools/versions.env` (decisions D24, D25, D26).
- `commit-check` is extended with the optional SpecVwr rules (decision D26): the config file `tools/commit/specvwr-rules.yaml` enables them per repository - this repository enables the no-AI-Co-authored-by-trailer rule; the feature-id-scope rule ships in its literal SpecVwr form but stays disabled here (the house convention carries non-feature scopes; the deviation is recorded in D26(g)).
- `make-readme` is an atomic build (decision D27): it validates all three README TXT sources before copying any; an invalid or an ambiguous source exits without partial copies.
- The readme-source marker is the colon-terminated token `readme-source:` (decision D27); the ambiguity reports name the offending file paths.
- The `REUSE.toml` `packs/**` annotation narrows to `packs/*/README.md` (decisions D28, D34): a pack that carries a file that carries its own SPDX header narrows the annotation (the python pack's dead-code whitelist is that file; it is not a gate script, so REQ-009's literal "gate script" is read as this condition).
- The pack READMEs state their pin sources truthfully (the consumer-side pins - the pom, package.json + pnpm-lock.yaml, global.json, the wrapper - vs the standard's `tools/versions.env` keys; `check-pins` never reads the pom/package.json/lock file) and their per-gate exit-code contracts; the French recipe corpus is corrected (the translation pass and the re-review's fixes: the vacuous-pass rendering "réussit sans rien vérifier", the batch leftovers, the split code tokens, the grammar and accent fixes) and the reuse-lint/coverage-pin documentation is aligned with the decisions (decisions D34, D35).

### Fixed

- Invalid UTF-8 in `tools/translation-languages.txt` is an unreadable config (GateError, exit 2) and the source language `en` is rejected (decision D27).
- The drift gate's heading-table probe narrows to `ValueError` (decision D27): an internal resolver failure surfaces as an operational error (exit 2) and never degrades to an informational skip.

## [1.1.0] - 2026-12-28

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
