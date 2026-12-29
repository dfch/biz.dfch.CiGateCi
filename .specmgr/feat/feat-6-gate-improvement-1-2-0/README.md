---
classification: null
created: '2026-12-28T22:45:54.111+01:00'
id: feat-6-gate-improvement-1-2-0
status: planning
type: feat
updated: '2026-12-29T07:38:24.255+01:00'
version: 1.0.0
---

# Feature: Gate Improvement 1.2.0

## Plan

### Overview

The v1.2.0 release of the CI gate standard. It delivers the work package TSK 56e9b389 seeded at the feat-4 close-out: the supply-chain gates deferred from v1.1.0 by decision D20 (SBOM generation in the language packs, the opt-in vuln-scan gate running OSV-Scanner over the SBOM, and the optional license-check gate - TSK 8c408671 items 6-8); the dead-code gate (blocking by default, one recipe and one CI job, per-pack tooling for python, dotnet, java, js-ts and lua, SQL deferred for lack of viable tooling, explicit per-pack whitelists as the only removal path); the gate expansion the owner confirmed on 2026-12-28 (the diagrams gate, the check-branch-flow gate, the per-pack build/format/test gates for dotnet, java and js-ts, and the optional Tier 2 items: coverage, property tests, breaking-changes, mutation tests and the SpecVwr commit-check rules); the hardening findings the three feat-4 reviews left open as non-blocking; and the de-heading ss follow-up (dfch/biz.dfch.SpecMgr issue #349). v1.1.0 is released (tag v1.1.0) and the mandatory gate set is unchanged; this feature releases v1.2.0.

### Requirements

- REQ-001: The open scope decisions are confirmed with the owner before the supply-chain items: the vuln-scan opt-in model (decided, D20) and its v1.2.0 bundling; whether the contracts and architecture packs join now or stay deferred (the D5 precedent).
- REQ-002: SBOM generation joins the language packs (java: cyclonedx-maven-plugin; js-ts and python: cdxgen) and feeds two downstream gates: the vuln-scan gate runs OSV-Scanner over the SBOM with the SpecMgrDemo baseline level gate (the baseline file carries the OSV identifier and the package - the SpecMgrDemo convention tools/security/osv-baseline.txt): a Critical or High finding stops in each case (exit 1), a finding that is not in the baseline stops (exit 1), a baseline line without a finding is a warning (exit 0), a tool failure stops (exit 1); the gate needs the network (api.osv.dev), hence opt-in per D20 - the mandatory set stays offline and universal; the optional license-check gate compares the SBOM licences against a permitted-licences list and folds in the NOTICE and license-attribution check (the SpecMgr model: the NOTICE lists the direct runtime dependencies; for the AGPL-family repositories).
- REQ-003: The dead-code gate: one just recipe and one CI job; tools/gates/dead_code.py detects the languages of the consuming repository and runs the configured per-pack tool (python: vulture, dotnet: roe dead-code, java: the PMD unusedcode ruleset, js-ts: knip, lua: luacheck; SQL deferred - no viable tooling); blocking by default (exit 1 on a finding, no WARN mode), a finding removed only through explicit per-pack configuration (packs/python/deadcode-whitelist, the roe.json entry points and ignore globs, the knip.json ignores, the PMD suppressions); the gate tests follow the test-gates pattern.
- REQ-004: The dead-code tools are pinned in tools/versions.env (VULTURE_VERSION, ROE_VERSION, PMD_VERSION, KNIP_VERSION, LUACHECK_VERSION) and check-pins is extended; every install path follows the standard's pinning rules (a pinned uvx version, a pinned dotnet tool manifest, a pinned npm package version, a digest-pinned container or a checksummed download).
- REQ-005: The diagrams gate: one just recipe and one CI job; renders diagrams/**/*.puml offline in the pinned PlantUML container (the PLANTUML_IMAGE digest in tools/versions.env), compares the result with the committed SVGs and fails on a stale or an orphaned SVG; a repository without diagrams exits 0; render-diagrams stays the builder, not a gate (the GraphMgr and SpecVwr precedent).
- REQ-006: The check-branch-flow gate: one just recipe and one pull_request_target CI job; a pull request into main must come from a release/* branch of this repository; fails closed (exit 2) without the event context or GITHUB_TOKEN, passes for other events and for a local run (the GraphMgr precedent).
- REQ-007: The per-pack build, format and test gates for the dotnet, java and js-ts packs (the GraphMgr dotnet trio as the model: format-dotnet after a locked restore with --verify-no-changes; build: locked restore, Release, warnings as errors; test-unit), with the toolchain each pack documents; python stays on lint-python and test-gates.
- REQ-008: The optional Tier 2 items (owner-confirmed 2026-12-28, adopted per consuming repository): the coverage gate (report-first: no threshold at adoption, the threshold set from the measured baseline; JaCoCo for java, Vitest v8 for js-ts, coverage.py for python, coverlet for dotnet), the property-test recipes (jqwik for java, fast-check for js-ts), the breaking-changes gate (oasdiff against the OpenAPI contract, only where a contract exists), the mutation-test recipes (PIT for java, Stryker for js-ts; nightly or manual cadence, not a per-PR gate), and the optional SpecVwr commit-check rules (the feature id as the commit scope; no Co-authored-by trailer for AI assistants).
- REQ-009: The REUSE annotation scope stays on the files that cannot carry a header: the packs/** annotation narrows to the pack READMEs when a pack carries a gate script (the script gets an own SPDX header); the reuse-lint recipe documentation records the rule - reuse lint stays the per-file licence check, the SPDX listing (reuse spdx) stays a release artifact.
- REQ-010: Every new gate is documented: the recipe TXTs (en/de/fr), the catalog SET entries and the README TXT variants for the supply-chain gates (vuln-scan, license-check), the diagrams and check-branch-flow gates, the per-pack build/format/test gates and the adopted optional gates; every new gate script follows the test-gates pattern; the dead-code documentation carries the per-pack suppression model and the SQL deferral.
- REQ-011: The feat-4 hardening findings are closed: make-readme validates all three sources before copying any (the atomic build, review improvement I2); verify-tools gains the digest-branch tests; the readme-source marker becomes specific and reports the offending file paths on ambiguity; invalid UTF-8 in tools/translation-languages.txt is an unreadable config (GateError, exit 2); the drift gate's heading-table probe narrows to ValueError; 'en' is rejected as a source language in tools/translation-languages.txt.
- REQ-012: After specmgr ships the ss spelling in the de heading table (dfch/biz.dfch.SpecMgr issue #349) and a specmgr version bump lands: switch the two retained sharp-s SOP headings ("Sicherheit und Vorsichtsmaßnahmen") in the German translations to ss and re-sync the de variant.
- REQ-013: v1.2.0 is released (just release 1.2.0); the full local gate run stays green on this repository at the feature tip.

### Acceptance Criteria

- [ ] ACC-001: The scope-decision record exists: the owner answers on the vuln-scan v1.2.0 bundling and on the contracts/architecture packs are recorded under Decisions Made before the supply-chain phase starts.
- [ ] ACC-002: SBOM generation runs per pack (java: cyclonedx-maven-plugin; js-ts and python: cdxgen); the vuln-scan gate runs OSV-Scanner over the SBOM with the SpecMgrDemo level gate - fixture tests: a Critical or High finding exits 1, a non-baseline finding exits 1, a stale baseline line is a warning (exit 0), a tool failure exits 1; it is opt-in and the mandatory set stays offline; the license-check gate compares the SBOM licences against the permitted-licences list and the NOTICE check folds into it.
- [ ] ACC-003: The dead-code gate passes on the repository and fails on a runtime-built seeded-dead-code scratch example (the test-gates pattern); a per-pack suppression removes a finding; SQL is reported as deferred, not failed.
- [ ] ACC-004: The five dead-code pins (VULTURE_VERSION, ROE_VERSION, PMD_VERSION, KNIP_VERSION, LUACHECK_VERSION) exist in tools/versions.env, check-pins passes on them, and every install path follows the standard's pinning rules.
- [ ] ACC-005: The diagrams gate exits 0 on a repository without diagrams, passes on committed up-to-date SVGs, and fails on a stale or an orphaned SVG (fixture); render-diagrams stays the builder, not a gate.
- [ ] ACC-006: check-branch-flow passes for a release/* pull request into main, fails for a non-release branch, and exits 2 without the event context or GITHUB_TOKEN (other events and a local run pass).
- [ ] ACC-007: The per-pack build, format and test gates for dotnet, java and js-ts run in CI with the documented toolchain; python stays on lint-python and test-gates.
- [ ] ACC-008: The Tier 2 items ship here as recipes, gates and rules - present and documented per pack: coverage is report-first (no threshold at adoption), the property-test and mutation recipes are available per pack, the breaking-changes gate runs only where an OpenAPI contract exists, and the commit-check rules are optional and SpecVwr-aligned; adoption and cadence are per consuming repository.
- [ ] ACC-009: The REUSE annotation scope rule is recorded in the reuse-lint recipe documentation - the packs/** annotation narrows to the pack READMEs when a pack carries a gate script and the script gets an own SPDX header - and reuse-lint stays green on the repository.
- [ ] ACC-010: Every new gate has its recipe TXT (en/de/fr), catalog SET entry and README TXT variant; the dead-code recipe documentation carries the per-pack suppression model and the SQL deferral; every new gate script has good/bad fixture tests under tests/.
- [ ] ACC-011: The hardening items are verified: make-readme validates all three sources before copying any (an invalid or ambiguous source exits without partial copies); the verify-tools digest-branch tests pass; the readme-source marker reports the offending paths; invalid UTF-8 in tools/translation-languages.txt exits 2 and 'en' is rejected; the drift gate's heading-table probe narrows to ValueError.
- [ ] ACC-012: After the specmgr version bump lands: the two German SOP headings use the ss spelling and the de variant re-sync passes check-translation-drift --strict.
- [ ] ACC-013: The tag v1.2.0 and the GitHub release exist with the manifest asset; tools/standard.env marks 1.2.0; the TSK 56e9b389 checkboxes for the delivered items are ticked and its de/fr variants re-synced.
- [ ] ACC-014: The full local gate run - the mandatory nine plus the repository's local gates - is green on the repository at the feature tip.

### Scope

#### Included

- The supply-chain trio: the per-pack SBOM generation (java: cyclonedx-maven-plugin; js-ts and python: cdxgen), the opt-in vuln-scan gate (OSV-Scanner over the SBOM, baseline level gate, the SpecMgrDemo model) and the optional license-check gate (permitted-licences list, folding in the NOTICE and license-attribution check).
- The dead-code gate: the just recipe and the CI job, tools/gates/dead_code.py with the per-pack tooling (python: vulture, dotnet: roe dead-code, java: PMD unusedcode, js-ts: knip, lua: luacheck), the blocking-by-default semantics with the per-pack whitelists, the five versions.env pins and the check-pins extension, the test-gates pattern tests, and the recipe documentation (en/de/fr) carrying the suppression model and the SQL deferral.
- The gate expansion confirmed by the owner on 2026-12-28: the diagrams gate, the check-branch-flow gate, the per-pack build/format/test gates for dotnet, java and js-ts, and the optional Tier 2 items (coverage, property tests, breaking-changes, mutation tests, the SpecVwr commit-check rules) - adopted per consuming repository.
- The REUSE annotation scope rule for packs that carry a gate script (the packs/** annotation narrows to the pack READMEs; the script gets an own SPDX header; the rule recorded in the reuse-lint recipe documentation).
- The feat-4 hardening findings: the make-readme atomic build, the verify-tools digest-branch tests, the specific readme-source marker, the tools/translation-languages.txt UTF-8 and 'en' handling, and the narrowed drift-gate heading-table probe.
- The documentation ripple: the recipe TXTs (en/de/fr), the catalog SET entries and the README TXT variants for every new gate; the de ss heading re-sync after the specmgr bump (SpecMgr #349).
- The v1.2.0 release (just release 1.2.0, manifest asset) and the TSK 56e9b389 checkbox updates.

#### Explicitly Out Of Scope

- The SQL dead-code tooling: deferred - no viable tooling exists (the gate reports SQL as deferred, not failed).
- The contracts and architecture packs: deferred unless the owner confirms they join v1.2.0 (the D5 precedent; the confirmation is REQ-001).
- A change to the mandatory gate set: it stays the nine gates of feat-1 REQ-005; the new gates are additive and the mandatory set stays offline and universal.
- The migration of the consuming repositories (SpecMgr, GraphMgr, SpecMgrDemo, LlmOps): their own features; adoption happens at their migration or refresh.
- The ss spelling fix itself in specmgr: that is dfch/biz.dfch.SpecMgr issue #349 in another repository; this feature waits for the version bump and then re-syncs the de variant.
- The feat-4 plan Design Note wording alignment (TSK item 26, optional): the feat-4 plan is historical; the correction folds in only if that plan is edited again.
- A per-PR cadence for the mutation-test recipes: they run nightly or manually by design (the SpecMgrDemo model).

### Dependencies

#### Depends On

- FEAT feat-1-ci-gate-standard (done): the skeleton, the standard and the marker; the mandatory nine-gate set this feature extends additively (decisions D1-D14).
- FEAT feat-4-v1-1-0-betterleaks-gate-documentation (done): the documentation mechanism (one TXT per recipe D16, the catalog SET D17, the generated README D18) and the translation gates (D21) every new gate document rides; the decisions D20/D21 that define the deferred scope.
- TSK 56e9b389-be88-4dac-ae4e-a0cf642df626: the v1.2.0 work package this feature implements; its checkboxes track the progress (ticked in the completing phases).
- Issue #6: the tracker of this feature (created 2026-12-28; the feat id was renamed from feat-0-... to feat-6-gate-improvement-1-2-0 via set_feat_id, per the house convention D3 applies).

#### Blocks

- The consuming-repository adoption (SpecMgr, GraphMgr, SpecMgrDemo, LlmOps): they adopt the new gates at their migration or refresh - their own features.
- The v1.2.0 standard version: it ships only with this feature's release (Task 900.100).

### Design Notes

Dead-code gate: the per-pack tool follows the language (python: vulture, dotnet: roe dead-code, java: the PMD unusedcode ruleset, js-ts: knip, lua: luacheck); SQL is deferred - no viable tooling exists. Blocking by default, no WARN mode: a finding is removed only through explicit per-pack configuration (whitelist/suppression), so the gate cannot silently rot. The tools are pinned in tools/versions.env; every install path follows the standard's pinning rules.

Vuln-scan and SBOM: opt-in per D20 - the mandatory set stays offline and universal. OSV-Scanner over the SBOM with the SpecMgrDemo baseline level gate (Critical or High stops in each case, a non-baseline finding stops, a stale baseline line warns, a tool failure exits 1; the baseline file carries the OSV identifier and the package, the SpecMgrDemo convention tools/security/osv-baseline.txt); the SBOM per pack (java: cyclonedx-maven-plugin; js-ts and python: cdxgen). Opt-in wiring: the standard ships the recipe, the gate script and the documentation; a consuming repository enables the gates in its own justfile and CI (recipe-only adoption, no standard-level switch). The license-check direction folds the NOTICE and license-attribution check into one gate (the SpecMgr model).

Diagrams: render-diagrams is the builder, the gate is the separate comparison (the GraphMgr and SpecVwr precedent): it renders offline in the digest-pinned PlantUML container (PLANTUML_IMAGE in versions.env), compares the result with the committed SVGs and fails on a stale or an orphaned SVG; a repository without diagrams exits 0.

check-branch-flow: a pull_request_target job (it needs the event context and GITHUB_TOKEN); it fails closed (exit 2) without them and passes for other events and for a local run (the GraphMgr precedent). The rule: a pull request into main must come from a release/* branch of this repository.

Per-pack build/format/test: the GraphMgr dotnet trio as the model (format after a locked restore with --verify-no-changes; build: locked restore, Release, warnings as errors; test-unit); python stays on lint-python and test-gates - a pure-python pack has no build step.

Tier 2 items: coverage is report-first (no threshold at adoption; the threshold set from the measured baseline); the mutation tests run nightly or manually, not as a per-PR gate; the breaking-changes gate (oasdiff) runs only where an OpenAPI contract exists; the property-test recipes are opt-in recipes.

Documentation and manifest discipline: every new gate rides the feat-4 mechanism - one recipe TXT per public recipe (D16), the catalog SET entry (D17), the README TXT variants (D18), the de/fr variants through the specmgr MCP; every new gate script follows the test-gates pattern (good and bad fixtures under tests/). The manifest regeneration rides with the phase-end commits that touch manifest-covered files (tools/gates/*.py, the justfile) so check-standard stays green at every phase boundary; the mid-feature regenerations record standard_version 0.0.0 until the release recipe writes 1.2.0 (cosmetic - check-standard never reads the field).

Order of work: the scope confirmation (phase 110) precedes the supply chain (120); then dead-code (130), the expansion (140), Tier 2 (150) and the hardening (160); then the documentation and translations (170), the quality gate and PR (180), the close-out and release (900). The de ss re-sync (900.120) is conditional on the specmgr bump (SpecMgr #349) and rides whenever the upstream lands. The ACC-014 gate run of Task 180.100 repeats at the finished tree after the close-out tasks (the feat-4 precedent: the run was repeated after the CHANGELOG and plan entry). TSK lifecycle: TSK 56e9b389 is switched to active at feature start (2026-12-28); its checkboxes are ticked in the phase that completes each item; the close-out (900.110) carries the final ticks, the de/fr re-sync and the status switch to done - the TSK ends as done.

### Related Decisions

- D20 (feat-4, owner, 2026-12-27): the supply-chain items (SBOM, vuln-scan, license-check) deferred to v1.2.0; vuln-scan is an opt-in gate - the mandatory set stays offline and universal; the contracts and architecture packs stay deferred (the D5 precedent). This feature implements the deferred scope (phase 120); the owner confirms the bundling in Task 110.100.
- D21 (feat-4, owner, 2026-12-28): the translation gate splits into check-translation-drift and check-translation-coverage - the de ss re-sync (Task 900.120) verifies through check-translation-drift --strict.
- D16/D17/D18 (feat-4, owner, 2026-12-27): the documentation mechanism every new gate rides - one TXT per public recipe (D16), the catalog SET (D17), the byte-identical generated README and its check gate (D18).
- D3 (feat-1): the house convention this feature follows - a GitHub issue is created before the feature and its number drives the feat folder (the convention predates D3, which applies it to the SpecMgr migration issue); issue #6 was created (2026-12-28) and this feature was renamed from feat-0-gate-improvement-1-2-0 to feat-6-gate-improvement-1-2-0 via set_feat_id.
- D5 (feat-1): the pack-deferral precedent - a pack lands when a repo first needs it; cited by D20 for the contracts and architecture packs, pending the owner answer (Task 110.100).

### Task List

#### Phase 100: Feature plan

- [x] Task 100.100: Create the tracking issue for the v1.2.0 scope (supply-chain, dead-code, gate expansion, hardening) with the references (TSK 56e9b389, the feat-4 decisions D20/D21).
- [x] Task 100.110: Write this feature document from the SpecMgr template, validate it, commit and push to the feat branch.
- [x] Task 100.120: Revise the plan after the refinement review.

#### Phase 110: Scope confirmation

- [x] Task 110.100: Confirm the open scope decisions with the owner before the supply-chain items: the vuln-scan v1.2.0 bundling (opt-in model decided, D20); whether the contracts and architecture packs join now or stay deferred (the D5 precedent); record the answers under Decisions Made.
- [x] Task 110.110: If the owner confirms the contracts and architecture packs join v1.2.0, revise this plan with a phase for the packs (new REQs, ACCs and tasks) before phase 120 starts.

#### Phase 120: Supply chain

- [x] Task 120.100: SBOM generation per language pack (java: cyclonedx-maven-plugin; js-ts and python: cdxgen).
- [x] Task 120.110: The vuln-scan gate: OSV-Scanner over the SBOM with a baseline level gate (the SpecMgrDemo model); opt-in per D20; the mandatory set stays offline and universal; recipe, CI job and the test-gates pattern tests.
- [x] Task 120.120: The optional license-check gate: the SBOM licences against a permitted-licences list; the NOTICE and license-attribution check folds in (the SpecMgr model).

#### Phase 130: Dead-code gate

- [x] Task 130.100: tools/gates/dead_code.py, the just recipe and the CI job: language detection and the per-pack tools (python: vulture, dotnet: roe dead-code, java: the PMD unusedcode ruleset, js-ts: knip, lua: luacheck); SQL is reported as deferred.
- [x] Task 130.110: The blocking-by-default semantics (exit 1 on a finding, no WARN mode) and the per-pack whitelists/suppressions (packs/python/deadcode-whitelist, the roe.json entry points and ignore globs, the knip.json ignores, the PMD suppressions); the test-gates pattern tests with good and bad examples.
- [x] Task 130.120: The versions.env pins (VULTURE_VERSION, ROE_VERSION, PMD_VERSION, KNIP_VERSION, LUACHECK_VERSION); check-pins extended; every install path follows the standard's pinning rules.

#### Phase 140: Gate expansion (Tier 1, owner-confirmed)

- [ ] Task 140.100: The diagrams gate: recipe and CI job; renders diagrams/**/*.puml offline in the pinned PlantUML container (PLANTUML_IMAGE digest in versions.env - the pin is added here, no diagram pin exists yet, verified 2026-12-28; check-pins extended), compares the result with the committed SVGs and fails on a stale or an orphaned SVG; a repository without diagrams exits 0; render-diagrams stays the builder (the GraphMgr and SpecVwr precedent); the fixture tests.
- [ ] Task 140.110: The check-branch-flow gate: recipe and pull_request_target CI job; a pull request into main must come from a release/* branch of this repository; fails closed (exit 2) without the event context or GITHUB_TOKEN; passes for other events and for a local run (the GraphMgr precedent); the fixture tests.
- [ ] Task 140.120: The per-pack build, format and test gates for the dotnet, java and js-ts packs (the GraphMgr dotnet trio as the model: format after a locked restore with --verify-no-changes; locked restore, Release, warnings as errors; test-unit), with the toolchain each pack documents; python stays on lint-python and test-gates.

#### Phase 150: Optional Tier 2 adoption

- [ ] Task 150.100: The coverage gate per pack (report-first: no threshold at adoption, the threshold set from the measured baseline; JaCoCo for java, Vitest v8 for js-ts, coverage.py for python, coverlet for dotnet).
- [ ] Task 150.110: The property-test recipes per pack (jqwik for java, fast-check for js-ts).
- [ ] Task 150.120: The breaking-changes gate (oasdiff against the OpenAPI contract; only for a consuming repository that carries a contract).
- [ ] Task 150.130: The mutation-test recipes per pack (PIT for java, Stryker for js-ts; nightly or manual cadence, not a per-PR gate).
- [ ] Task 150.140: commit-check extended with the optional SpecVwr rules (the feature id as the commit scope; no Co-authored-by trailer for AI assistants).

#### Phase 160: Hardening (the feat-4 review findings)

- [ ] Task 160.100: make-readme: validate all three sources before copying any (the atomic build; review improvement I2).
- [ ] Task 160.110: The verify-tools digest-branch tests (tag resolves with a matching digest, no RepoDigests, a differing digest).
- [ ] Task 160.120: The readme-source marker made specific (a colon-terminated token or structured source metadata) and the offending file paths reported on ambiguity.
- [ ] Task 160.130: tools/translation-languages.txt: invalid UTF-8 is an unreadable config (GateError, exit 2); the source language 'en' is rejected.
- [ ] Task 160.140: The drift gate's heading-table probe narrowed to ValueError instead of every Exception.

#### Phase 170: Documentation and translations

- [ ] Task 170.100: The recipe TXTs (en) of the dead-code, diagrams and check-branch-flow gates (purpose, command, parameters, exit codes 0/1/2, findings and fix, CI job mapping).
- [ ] Task 170.110: The recipe TXTs (en) of the per-pack build/format/test gates, the adopted optional gates and the supply-chain gates (vuln-scan, license-check).
- [ ] Task 170.120: The catalog SET entries and the README TXT variants; the REUSE annotation scope rule recorded in the reuse-lint recipe documentation (the packs/** narrowing when a pack carries a gate script; the script gets an own SPDX header).
- [ ] Task 170.130: The de/fr variants of every new EN document (same ids, EN untouched).
- [ ] Task 170.140: Run make-readme (README.md, README.de.md, README.fr.md); check-readme green; check-translation-drift --strict green.

#### Phase 180: Quality gate and PR

- [ ] Task 180.100: The full local gate run green (the mandatory nine plus the new repository-local gates); the CHANGELOG entry.
- [ ] Task 180.110: The PR to dev; the CI run green.

#### Phase 900: Close-out

- [ ] Task 900.100: Owner-run: just release 1.2.0 (manifest, tag v1.2.0, the GitHub release with the manifest asset); tools/standard.env marks 1.2.0.
- [ ] Task 900.110: The TSK 56e9b389 checkbox ticks for the delivered items, the de/fr variant re-sync, a Recent Updates entry and the status switch to done.
- [ ] Task 900.120: The de ss heading re-sync after the specmgr bump (SpecMgr #349) - conditional, it rides when the upstream lands.

## Progress

### Current Status

**As of 2026-12-29**: Phase 130 (dead-code gate) is complete - the standard ships the dead-code gate (tools/gates/dead_code.py; the recipe dead-code and the CI job dead-code, 18 jobs): it detects the languages of the consuming repository at its root (the sbom.py markers, extended: pyproject.toml/uv.lock -> python, *.csproj/*.sln/*.slnx -> dotnet, pom.xml/build.gradle(.kts) -> java, package.json -> js-ts, *.lua/.luacheckrc -> lua, *.sql -> deferred) and runs the configured per-pack tool - python: vulture (the SpecMgr precedent, the pinned uvx version, --min-confidence 60, the whitelist packs/python/deadcode-whitelist); dotnet: roe dead-code (the pinned dotnet tool manifest, the roe.json suppressions); java: PMD with the generated unusedcode ruleset (the checksummed download, the OSV-Scanner pattern, the @SuppressWarnings suppressions); js-ts: knip (the pinned npm package, the knip.json ignores); lua: luacheck (the checksummed download of the Linux x86_64 binary, the .luacheckrc config); SQL is reported as deferred (no viable tooling) and never failed on. Blocking by default: exit 1 on any finding, no WARN mode; the exit contract is the house 0/1/2. The five pins (VULTURE_VERSION, ROE_VERSION, PMD_VERSION, KNIP_VERSION, LUACHECK_VERSION) plus the two checksums (PMD_SHA256, LUACHECK_SHA256) are in tools/versions.env; check-pins requires them and CYCLONEDX_MAVEN_PLUGIN_VERSION (decision D24). The whitelist ships documented with no entries (the pinned vulture finds no dead code in this repository). The manifest is regenerated mid-feature (22 files, standard_version 0.0.0, the pin in tools/standard.env; check-standard green). TSK 56e9b389-be88-4dac-ae4e-a0cf642df626 has its three phase-130 checkboxes ticked in en/de/fr. The mandatory nine-gate set is unchanged and stays offline and universal. Next is phase 140 (gate expansion).

### Blockers

- The de ss heading re-sync (Task 900.120) waits on dfch/biz.dfch.SpecMgr issue #349: specmgr must ship the ss spelling in the de heading table (the two SOP headings map through the table, so a local replacement would break parsing and the drift check - the feat-4 lesson) and a specmgr version bump must land here first.
- RESOLVED (phase 110, recorded as D22): the owner scope confirmation is in - the supply-chain trio bundles in v1.2.0; the contracts and architecture packs stay deferred (the D5 precedent); phase 120 is unblocked.
- None else open at creation.

### Updates

<!-- Newest entry first -- prepend new entries directly below this comment. -->

#### 2026-12-29T06:36:27.822Z - Phase 130: Dead-code gate

Phase 130 delivered. The dead-code gate (tools/gates/dead_code.py; the recipe dead-code and the CI job dead-code, 18 jobs) detects the languages of the consuming repository at its root (the sbom.py manifest markers, extended by the task 130.100 markers: pyproject.toml/uv.lock -> python, *.csproj/*.sln/*.slnx -> dotnet, pom.xml/build.gradle/build.gradle.kts -> java, package.json -> js-ts, *.lua/.luacheckrc -> lua, *.sql -> deferred; a repository without a marker passes with the message "no language") and runs the configured per-pack tool: python - vulture (the SpecMgr precedent; VULTURE_VERSION, the pinned uvx version; --min-confidence 60, the standard noise exclusions; the whitelist packs/python/deadcode-whitelist/*.py scanned with the repository); dotnet - roe dead-code (ROE_VERSION; the consuming repository pins roe in its dotnet tool manifest and commits it - the java-pack Maven Wrapper model; the gate verifies the pin, runs dotnet tool restore and dotnet roe dead-code; the roe.json entryPoints/roots/deadCode.ignore suppressions); java - PMD with the generated unusedcode ruleset (PMD_VERSION/PMD_SHA256, the checksummed download, the OSV-Scanner pattern; the Unused* rules of PMD 7 - PMD 7 has no single unusedcode ruleset; the PMD suppressions, @SuppressWarnings with the rule name); js-ts - knip (KNIP_VERSION, the pinned npm package, the cdxgen pattern; the knip.json ignores); lua - luacheck (LUACHECK_VERSION/LUACHECK_SHA256, the checksummed download of the Linux x86_64 binary, the OSV-Scanner pattern; the .luacheckrc config, discovered from the working directory - the gate runs it at the root). SQL is DEFERRED (no viable tooling): the gate prints "SQL: deferred - no viable tooling" (informational) and never fails on it. Blocking by default (task 130.110): exit 1 on any finding, no WARN mode; the exit contract is the house 0/1/2. The five pins plus the two checksums of the checksummed downloads are in tools/versions.env (task 130.120); check-pins requires all seven and CYCLONEDX_MAVEN_PLUGIN_VERSION (decision D24 supersedes the D23(d) exclusion). The whitelist ships documented with no entries: the pinned vulture (2.16) finds no dead code in this repository (the pytest handling of vulture covers tests/, the gate scripts are fully referenced); the surface is ready for the first justified entry. Tests: tests/test_dead_code.py (the detection per marker fixture, the SQL deferral, the pin and manifest errors, the usage; the vulture tests with the uvx skip marker - the clean scratch repo passes, the runtime-built seeded dead code fails, the whitelist removes the findings, this repository passes; the roe, knip, luacheck and PMD invocation tests with toolchain skip markers), plus the check-pins and wrapper extensions; the offline suite stays intact (141 tests, 1 skip without the PMD cache). The manifest is regenerated (22 files; STANDARD_VERSION stays 1.1.0; the pin in tools/standard.env; check-standard green). The language packs carry the dead-code wiring (the tool, the install path and the suppression model per pack; packs/sql carries the deferral). The three phase-130 TSK items are ticked in en/de/fr. The gate run against this repository: dead-code PASS (python detected; vulture 2.16 via the pinned uvx; 0 findings).

#### 2026-12-29T06:20:26.655Z - Phase 120: Supply chain

Phase 120 delivered. The sbom recipe (tools/gates/sbom.py) makes the CycloneDX SBOMs into build/sbom/*.cdx.json (the SpecMgrDemo output convention): the python and js-ts packs via cdxgen (the npm package @cyclonedx/cdxgen, CDXGEN_VERSION pinned, installed by the builder into build/tools/cdxgen with npm; the license-compliance profile; --no-install-deps and the venv selectors taken away, so the SBOM reflects the manifests and the lock file, not the machine), the java pack via the Maven Wrapper with the pinned cyclonedx-maven-plugin (CYCLONEDX_MAVEN_PLUGIN_VERSION); a repository without a manifest gets an empty SBOM (the SpecMgrDemo convention). The vuln-scan gate (tools/gates/vuln_scan.py; the recipe vuln-scan has sbom as prerequisite; CI job) runs the checksummed-download OSV-Scanner (OSV_SCANNER_VERSION/OSV_SCANNER_SHA256, Linux x86_64, the SpecMgrDemo model) over the SBOM against api.osv.dev and applies the SpecMgrDemo baseline level gate (Critical or High stops in each case, a finding that is not in the baseline stops, a stale baseline line warns); the baseline tools/security/osv-baseline.txt starts empty. The gate fails closed and exits 1 in every failure mode - the deviation of the house 0/1/2 contract, pinned by REQ-002, documented in the script docstring. The license-check gate (tools/gates/license_check.py; recipe and CI job) compares the SBOM licences with tools/license/permitted-licenses.txt (seed: MIT, Apache-2.0, BSD-2-Clause, BSD-3-Clause, ISC, 0BSD, Unlicense, CC0-1.0, Python-2.0 - per-repo configuration) and the table of names tools/license/license-names.txt (the library license-expression parses the SPDX expressions, the SpecMgrDemo model), and folds in the NOTICE check (the SpecMgr model: the NOTICE must list the direct runtime dependencies; the check is skipped where no NOTICE file exists). The exit contract of license-check is the house 0/1/2. check-pins is extended (CDXGEN_VERSION, OSV_SCANNER_VERSION and OSV_SCANNER_SHA256 are required keys; a *_SHA256 key must be a sha256 value); license-expression joins the dev group (locked by uv.lock). Tests: tests/test_vuln_scan.py (the level gate and the fail-closed contract on the fixture reports and baselines, the tool run with a stub through the OSV_SCANNER_BIN seam), tests/test_license_check.py (the good and bad fixture trees, the NOTICE cases), tests/test_sbom.py (the pack detection, the empty SBOM, the cdxgen run behind an npm skip marker), plus the check-pins and wrapper extensions; the offline suite stays intact (119 tests). The manifest is regenerated (21 files; the mid-feature standard_version 0.0.0 per the plan, STANDARD_VERSION stays 1.1.0; the pin in tools/standard.env; check-standard green). The language packs carry the SBOM wiring (packs/java: the cyclonedx-maven-plugin recipe; packs/js-ts and packs/python: the cdxgen recipe). The three phase-120 TSK items are ticked in en/de/fr. The gate run against this repository: sbom PASS (11 components from uv.lock), vuln-scan PASS (0 findings, empty baseline), license-check PASS (all licences permitted, no NOTICE file in this repository).

#### 2026-12-28T23:00:54.610Z - Phase 110: Scope confirmed (D22)

The owner answered on 2026-12-28 and the answers are recorded as decision D22 under the new Decisions Made section: the supply-chain trio (per-pack SBOM generation, the opt-in vuln-scan gate with the SpecMgrDemo baseline level gate, the optional license-check gate with the NOTICE fold-in) bundles in v1.2.0; the contracts and architecture packs stay deferred per the D5 precedent, so Task 110.110's condition proved false - it is ticked as resolved without revision and no plan revision is needed. Both phase-110 tasks are ticked; the supply-chain blocker is resolved; TSK 56e9b389-be88-4dac-ae4e-a0cf642df626 has its first checkbox (the scope confirmation) ticked in en/de/fr. Phase 120 (supply chain) is next and unblocked.

#### 2026-12-28T22:59:10.466Z - Phase 100: Feature plan complete

Phase 100 delivered. The plan was created from the SpecMgr template and validated (validate full=False: valid, 0 errors). Issue #6 was created and the feature renamed from feat-0-gate-improvement-1-2-0 to feat-6-gate-improvement-1-2-0 via set_feat_id (task 100.100). The refinement review's findings were applied (task 100.120): the vuln-scan level-gate pinning in REQ-002/ACC-002, the supply-chain documentation enumeration, the Task 110.110 contingency, the TSK lifecycle, the Overview NOTICE-check fix, the D3 attribution rewording, the Current Status narrative, the ACC-008 restatement, the gate-run timing, the opt-in wiring sentence and the PLANTUML_IMAGE pin note. TSK 56e9b389-be88-4dac-ae4e-a0cf642df626 was switched to active (en/de/fr). The phase-end commit carries the plan and the TSK activation; the push of the feat-6 branch rides with the final PR step (task 180.110) per the orchestrator's instructions - no push before the end.

#### 2026-12-28T22:44:50.492Z - Tracking issue #6 created; feature renamed

Issue #6 (v1.2.0: supply-chain gates, dead-code gate, gate expansion and hardening) created in dfch/biz.dfch.CiGateCi; the feature renamed from feat-0-gate-improvement-1-2-0 to feat-6-gate-improvement-1-2-0 via set_feat_id (the D3 convention: the issue number drives the feat folder). Task 100.100 delivered.

#### 2026-12-28T21:45:53.386Z - Created

The plan drafted from TSK 56e9b389-be88-4dac-ae4e-a0cf642df626 (the v1.2.0 work package seeded at the feat-4 close-out): the supply-chain items deferred by decision D20 (SBOM, vuln-scan, license-check), the dead-code gate (blocking by default, per-pack tooling, SQL deferred), the gate expansion the owner confirmed on 2026-12-28 (diagrams, check-branch-flow, the per-pack build/format/test gates, the optional Tier 2 items), the feat-4 review hardening findings, the de ss follow-up (SpecMgr #349) and the v1.2.0 release. The tracking issue is to be created as Task 100.100; the feature keeps the default feat-0 id until then.

### Decisions Made

<!-- Newest entry first -- prepend new entries directly below this comment. -->

#### 2026-12-29T06:36:27.822Z - D24: Phase 130 dead-code wiring decisions

Phase 130 settled the implementation decisions (the plan pinned the contract - REQ-003/REQ-004; these are the wiring): (a) The language detection reads the root markers (the sbom.py detection precedent, extended by the task 130.100 markers: *.csproj/*.sln/*.slnx -> dotnet, build.gradle/build.gradle.kts -> java, *.lua/.luacheckrc -> lua, *.sql -> deferred); a repository without a root marker passes with the message "no language" (the sbom builder writes an empty SBOM for a repository without manifests). (b) The python scan scope is the repository root with the standard noise exclusions (.venv, build, dist, node_modules, the caches - dependency and build output, never first-party code) and --min-confidence 60 (the SpecMgr invocation); the whitelist packs/python/deadcode-whitelist/*.py is scanned with the repository (vulture matches names across all scanned files, so no separate vulture path is needed). (c) The whitelist ships with no entries: the pinned vulture (2.16) finds no dead code in this repository - the pytest handling of vulture does not report test_* functions/methods and Test* classes in test files, and the gate scripts are fully referenced; the surface is documented and ready for the first justified entry (a speculative entry would mask future real dead code of the same name). (d) check-pins REQUIRED_KEYS: the five dead-code pins plus the two checksums of the checksummed downloads are required (the OSV-Scanner pattern pins the version and the sha256 together); CYCLONEDX_MAVEN_PLUGIN_VERSION joins them, superseding the D23(d) exclusion - the task pins "all five keys go into REQUIRED_KEYS - the file carries the full standard set", and consistency requires the java-pack SBOM pin to get the same treatment (the sbom builder's GateError when the key is missing is unchanged). (e) The roe install path is manifest-verified, not gate-installed: the consuming repository pins roe in its dotnet tool manifest (.config/dotnet-tools.json or dotnet-tools.json) and commits it (the java-pack Maven Wrapper model); the gate verifies that the manifest pins ROE_VERSION and stops with GateError on a missing or a wrong pin - the gate never edits the committed manifest of the consuming repository. (f) The PMD unusedcode ruleset is generated by the gate into the PMD cache folder (build/tools/, the version-named subfolder; unusedcode.xml) - PMD 7 has no single unusedcode ruleset; the ruleset carries the Unused* rules of the bestpractices and errorprone categories. (g) The seeded-dead-code bad example is built at runtime under the test tmp dir (the test_secret_scan.py scratch-repo pattern): the seeded dead code is never a file of this repository - the repo's own dead-code gate would find it. (h) The PMD, knip and luacheck invocation tests skip unless their toolchain is available (java plus the PMD cache in build/tools, npm plus the registry or the knip cache, GitHub reachability or the luacheck cache); the PMD archive (117 MB) is never downloaded by the suite - the path was verified manually at the phase boundary.

#### 2026-12-29T06:20:26.655Z - D23: Phase 120 supply-chain wiring decisions

Phase 120 settled four implementation decisions (the plan pinned the contract; these are the wiring): (a) cdxgen is installed as the pinned npm package (@cyclonedx/cdxgen, CDXGEN_VERSION of tools/versions.env; the standard's pinning rule "a pinned npm package version") - cdxgen is not a Python package (the PyPI lookup 404s, verified 2026-12-29), so a uvx route does not exist; the builder installs it into build/tools/cdxgen with npm, and it takes the venv selectors (VIRTUAL_ENV, UV_PROJECT_ENVIRONMENT) away from the run and passes --no-install-deps, because cdxgen otherwise installs the scanned project into the active environment and instruments it into the SBOM (observed with cdxgen 12.9.3). (b) The license-check gate follows the SpecMgrDemo model with two per-repo configuration files: the permitted-licences list (tools/license/permitted-licenses.txt, the permission) and the table of names (tools/license/license-names.txt, the identity of the free names - the seed maps "BSD License" to BSD-3-Clause for colourama 0.4.6, verified against its LICENSE.txt); the exit contract is the house 0/1/2 (the SpecMgrDemo model dictates no deviation here: its license_check.py has the same contract). (c) The vuln-scan gate fails closed: every stop - a tool failure, a missing input, a download with another checksum, a wrong or twice baseline line, a vulnerability that no group names - exits 1, never 2 (REQ-002 pins the SpecMgrDemo semantics; the deviation of the house GateError-exit-2 convention is documented in the script docstring and in the recipe comment). (d) CYCLONEDX_MAVEN_PLUGIN_VERSION pins the java-pack SBOM plugin but is not in check-pins REQUIRED_KEYS (the python-only repositories do not need it; the builder stops with GateError when a pom.xml exists and the key is missing).

#### 2026-12-28T23:00:54.610Z - D22: v1.2.0 scope confirmed - supply-chain trio bundles; contracts/architecture packs stay deferred

The owner answered on 2026-12-28 (recorded by the orchestrator): (a) the supply-chain trio is CONFIRMED to ship in v1.2.0 - the per-pack SBOM generation (java: cyclonedx-maven-plugin; js-ts and python: cdxgen), the opt-in vuln-scan gate (OSV-Scanner over the SBOM, the SpecMgrDemo baseline level gate) and the optional license-check gate (permitted-licences list, folding in the NOTICE and license-attribution check); D20's deferred scope is delivered by phase 120. (b) The contracts and architecture packs STAY DEFERRED per the D5 precedent - a pack lands when a repo first needs it; they do not join v1.2.0, Task 110.110's condition is therefore not met and no plan revision is needed.

### Related PRs / Commits

- [Issue #6](https://github.com/dfch/biz.dfch.CiGateCi/issues/6): the tracker of this feature - per the house convention D3 applies, the issue precedes the feature and its number drives the feat folder; the id was renamed from feat-0-gate-improvement-1-2-0 to feat-6-gate-improvement-1-2-0 via set_feat_id.
- TSK 56e9b389-be88-4dac-ae4e-a0cf642df626 (docs/tsk/en/56/): the v1.2.0 work package seeded at the feat-4 close-out (latest scope commit a2d1125 on dev); its checkboxes track this feature's progress.
- FEAT feat-4-v1-1-0-betterleaks-gate-documentation / PR #5 (merged): the predecessor - the v1.1.0 release and decisions D15-D21.

### More Information

- The precedents named in the scope, as implementation references: GraphMgr (the check-branch-flow gate and the dotnet build/format/test trio), SpecVwr (the diagrams builder pattern and the commit-check rules), SpecMgrDemo (the OSV-Scanner vuln-scan, the report-first coverage and the property/mutation models), SpecMgr (the vulture dead-code precedent and the NOTICE model).
- dfch/biz.dfch.SpecMgr issue #349: the upstream ss spelling fix in the de heading table; Task 900.120 waits for it and the specmgr version bump.
- The TSK handoff lives under docs/tsk/en/56/ with de/fr variants; its checkboxes track this feature's progress and its variants re-sync when the EN source updates.
- v1.1.0 is released (tag v1.1.0, the GitHub release with the manifest asset); the mandatory gate set is unchanged - the nine gates of feat-1 REQ-005; every new gate is additive.
