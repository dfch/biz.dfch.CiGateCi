---
classification: null
created: '2026-12-27T18:09:44.873+01:00'
id: feat-4-v1-1-0-betterleaks-gate-documentation
status: planning
type: feat
updated: '2026-12-27T18:09:44.873+01:00'
version: 1.0.0
---

# Feature: v1.1.0 Betterleaks Secret Scan, Gate Documentation and Translations

## Plan

### Overview

The v1.1.0 release of the CI gate standard. It replaces the feature-frozen gitleaks with betterleaks v2 as the secret scan (decision D15, confirmed by the owner), closes the documentation gap the handoff TSK named (one TXT per public just recipe, a catalog SET, and a README that is generated from a SpecMgr TXT with a byte-identical copy and a check gate), delivers DE and FR translations of every i18n-eligible SpecMgr document, and adds the two recipes the owner asked for: check-translations (WARNs when a translation drifted) and verify-tools. The supply-chain items of the handoff (SBOM, vuln-scan, license-check) and the contracts/architecture packs are deferred to v1.2.0 by the owner (decision D20). Source: TSK 8c408671-d0ee-4db7-bc97-a407203ee2d0 and the owner requirements of 2026-12-27.

### Requirements

- REQ-001: The secret-scan gate runs betterleaks v2 in offline detection mode from a digest-pinned container: BETTERLEAKS_IMAGE replaces GITLEAKS_IMAGE in tools/versions.env, the scan uses --redact and exits 1 on a finding, and never sends credentials to providers (no -v/--validate); check-pins requires the new key; the cosign signature is verified once at pin-set time (owner step, network) and recorded in the version-table TXT.
- REQ-002: Every public just recipe has exactly one TXT under docs/txt covering purpose, command, parameters, exit codes (0/1/2), finding interpretation and fix, and the CI job mapping; every recipe added later gets one too.
- REQ-003: One catalog SET indexes every recipe TXT (Items as typed cross-references) and carries the "how to add a gate" and the check-standard deviations/refresh flow content.
- REQ-004: The README content lives in one SpecMgr TXT; make-readme produces README.md, README.de.md and README.fr.md as byte-identical full copies (frontmatter, body and Updates included, decision D18) of the en/de/fr variants; the check-readme gate fails when any of the three differs from its variant.
- REQ-005: Every i18n-eligible SpecMgr document of this repository (SOP, TXT, TSK, SET; feat documents are excluded - they are always English) has de and fr variants created through the specmgr MCP: same id, EN source untouched, headings validated through the packaged de/fr tables.
- REQ-006: A check-translations recipe reports WARN lines for translation drift (structural or stale, via the specmgr check_translation_drift) and for missing variants, exits 0 in WARN mode and 1 with --strict; a CI job runs the plain recipe (check-workflows forbids arguments in run steps).
- REQ-007: A verify-tools recipe compares the installed tool versions with tools/versions.env; a CI job runs it, proving the composite setup action installs what the file declares.
- REQ-008: Every gate stays green on this repository (the mandatory set plus lint-python, test-gates and the new gates); the standard manifest is regenerated for 1.1.0; v1.1.0 is released with the manifest asset.

### Acceptance Criteria

- [ ] ACC-001: secret-scan passes on the repository and fails on a runtime-built seeded-secret scratch repo; GITLEAKS_IMAGE is gone from versions.env and check-pins passes on BETTERLEAKS_IMAGE.
- [ ] ACC-002: every public recipe of just --summary has exactly one TXT under docs/txt, and just validate (specmgr lint) passes on all documents.
- [ ] ACC-003: the catalog SET resolves: every recipe TXT is listed in its Items and every listed reference resolves to an existing document.
- [ ] ACC-004: check-readme passes on the tree; a direct edit of README.md makes it fail; README.de.md and README.fr.md match their variants byte for byte.
- [ ] ACC-005: every document id under docs/ has de and fr variants (feat excluded); check-translations is silent in WARN mode and exits 0 with --strict.
- [ ] ACC-006: verify-tools reports every installed version equal to versions.env; the CI jobs check-translations, verify-tools and check-readme pass.
- [ ] ACC-007: the tag v1.1.0 and the GitHub release exist with the manifest asset; tools/standard.env marks 1.1.0; the TSK 8c408671 checkboxes for the delivered items are ticked.

### Scope

#### Included

- The betterleaks switch: versions.env, secret_scan.py, check_pins.py, the seeded-secret test, and the EN updates of the version-table TXT (7818b7e6) and the CI Gate Standard SOP (5a8470d9).
- The per-recipe TXTs for every public recipe and the catalog SET.
- The README TXT, the make-readme build recipe, the check-readme gate, and the generated README.md, README.de.md and README.fr.md.
- The DE and FR variants of every i18n-eligible document, including the TSK handoff.
- The check-translations and verify-tools recipes/gates with their CI jobs; the "running the gates" quickstart in the README.
- The manifest regeneration, the v1.1.0 release, and the TSK checkbox updates.

#### Explicitly Out Of Scope

- The supply-chain gates (SBOM, vuln-scan, license-check): v1.2.0, decision D20.
- The contracts and architecture packs: deferred, decision D20 (D5 precedent).
- Migration of the consuming repositories (SpecMgr, GraphMgr, SpecMgrDemo): their own features; SpecMgrDemo's gitleaks config conversion happens at its migration.
- The betterleaks v1-to-v2 move in LlmOps feat-135: that repository's own work (its PR #10082 is pending).
- A human review of the DE/FR translation quality: an owner step, not a gate.
- A change to the mandatory gate set: it stays the nine gates of feat-1 REQ-005; the new gates are optional and repo-local.

### Dependencies

#### Depends On

- feat-1-ci-gate-standard (done): the skeleton, the standard and the marker.
- Issue #4: the tracker of this feature (its number drives the feat folder, decision D3 of feat-1).

#### Blocks

- v1.2.0: the supply-chain scope settles with the owner answers of this feature.
- The estate-wide betterleaks alignment: consuming repos switch at their migration or refresh.

### Design Notes

betterleaks: the digest pin stays the gate-level control; cosign verification needs network (keyless) and is therefore an owner step at pin-set time, recorded in the version-table TXT - the gate stays offline. The exact v2.0.3 image path, CLI flags and cosign identity are verified against the real release before the pin (the handoff's claims are treated as claims). The estate briefly runs betterleaks v1 (LlmOps feat-135 via MegaLinter) and v2 side by side; the SOP notes the split so nobody "fixes" it.

Seeded-secret fixture: a fixture file with a secret must never be committed (the repo's own secret-scan scans the history), so the test builds a scratch repo at runtime; secret_scan.py gains a --root DIR seam (the check_standard.py pattern) and a Docker skip marker keeps the offline test suite intact.

Per-recipe TXTs: created through the specmgr MCP so the validate gate lints them; the catalog SET is created last because its Items reference the TXT uuids; in the de/fr SET variants the Items keep the TAG-uuid-title shape (the uuid is never translated) - verified at creation.

README: the TXT is the source of truth; the build is a byte-identical full copy (owner decision D18 - start with the full copy; GitHub renders the frontmatter as raw text, an accepted trade-off, and stripping it later is a contained transform change shared by build and check). A generated-from/do-not-edit note cannot be appended (that would break byte-identity) and lives instead as an HTML comment inside the TXT body. make-readme and check-readme are optional gates: the mandatory set is unchanged.

check-translations: it enumerates the tracked docs/*/de and docs/*/fr variants, makes one uvx call into the specmgr check_translation_drift (SPECMGR_VERSION read from versions.env at runtime, never hardcoded), and prints WARN lines for structural drift, staleness and missing variants (an EN doc without de/fr). Exit 0 by default; --strict exits 1. The CI job runs the plain recipe, so the warning behaviour lives in the recipe.

verify-tools: binary tools are checked offline; container digests via Docker. In CI the job proves the setup action installs what versions.env declares; locally it catches dev-machine drift.

Manifest: the justfile and tools/gates/*.py are manifest-covered, so every commit that touches them regenerates tools/standard-manifest.json and the pin in tools/standard.env in the same change - otherwise the repo's own check-standard fails. The release recipe finalises the manifest at tag time.

Order of work: code first (betterleaks, recipes, gates), then the English documents (recipe TXTs, SET, README TXT, SOP/TXT updates), then the de/fr translations (a variant requires its EN source), then the README build, then the quality gate, the PR and the release. check-translations is silent only once the translations are complete.

### Related Decisions

- D15-D20, recorded under "Decisions Made" below (owner, 2026-12-27).

### Task List

#### Phase 100: Feature plan

- [x] Task 100.100: Create tracking issue #4 with the v1.1.0 scope, the deferred items and the references.
- [x] Task 100.110: Write this feature document from the SpecMgr template, validate it, commit and push to the feat-4 branch.

#### Phase 110: betterleaks switch

- [ ] Task 110.100: Set up the worktree (uv sync; pre-commit install) so the local gates run.
- [ ] Task 110.110: Verify the betterleaks v2.0.3 facts against the real release (image path, CLI flags, cosign identity) and capture the digest.
- [ ] Task 110.120: versions.env: BETTERLEAKS_IMAGE replaces GITLEAKS_IMAGE; check_pins.py REQUIRED_KEYS and the pin-test fixtures follow.
- [ ] Task 110.130: secret_scan.py: the betterleaks v2 offline scan (--redact, exit 1 on a finding, no -v/--validate) and the --root seam; the worktree-aware mount and safe.directory stay.
- [ ] Task 110.140: The seeded-secret test: a runtime-built scratch repo and a Docker skip marker; secret-scan passes on the repository and fails on the fixture.

#### Phase 120: New recipes and gates

- [ ] Task 120.100: check_translations.py and the check-translations recipe (WARN default, --strict, missing-variant warnings).
- [ ] Task 120.110: The verify-tools recipe and script (installed versions equal tools/versions.env).
- [ ] Task 120.120: The make-readme build recipe (byte-identical full copies of the en/de/fr README TXT variants).
- [ ] Task 120.130: The check_readme gate and recipe (the three READMEs equal the extracted variants byte for byte).
- [ ] Task 120.140: The CI workflow jobs for check-translations, verify-tools and check-readme (one run step each, job id = recipe).
- [ ] Task 120.150: Gate tests with good/bad fixtures for the new scripts.

#### Phase 130: English documentation

- [ ] Task 130.100: The per-recipe TXTs for every public recipe (create_txt; purpose, command, parameters, exit codes, findings and fix, CI mapping).
- [ ] Task 130.110: The README TXT (current content, the running-the-gates quickstart, the catalog pointer, the do-not-edit HTML comment).
- [ ] Task 130.120: The catalog SET (Items reference the recipe TXTs; Description carries how to add a gate and the deviations/refresh flow).
- [ ] Task 130.130: The EN updates of the version-table TXT (7818b7e6) and the CI Gate Standard SOP (5a8470d9) for betterleaks, including the v1/v2 estate-split note.
- [ ] Task 130.140: Generate README.md via make-readme; check-readme green.

#### Phase 140: Translations

- [ ] Task 140.100: The DE variants of every document (create with language de and the same id; EN untouched).
- [ ] Task 140.110: The FR variants likewise.
- [ ] Task 140.120: Generate README.de.md and README.fr.md; check-readme and check-translations (--strict) green.

#### Phase 150: Quality gate and release

- [ ] Task 150.100: Regenerate the manifest and the standard.env pin (1.1.0) with the justfile and gate changes.
- [ ] Task 150.110: The full local gate run green; the CHANGELOG entry; the TSK 8c408671 checkbox updates.
- [ ] Task 150.120: The PR feat-4 to dev; the CI run green.
- [ ] Task 150.130: Owner-run: just release 1.1.0 (manifest, tag, release asset); every gate green on the repository (TSK item 13).

#### Phase 900: Close-out

- [ ] Task 900.100: Review the feature against the acceptance criteria, close issue #4, set status done.

## Progress

### Current Status

**As of 2026-12-27**: feat-4 created from issue #4 and the TSK 8c408671 handoff. The owner confirmed the open decisions of the handoff; they are recorded as D15-D20 below. Nothing is implemented yet; the worktree carries branch feat-4 from dev at the handoff commit. The work runs code first (betterleaks, recipes, gates), then the English documents, then the de/fr translations, then the quality gate, the PR and the release.

### Blockers

- None.

### Updates

<!-- Newest entry first -- prepend new entries directly below this comment. -->

#### 2026-12-27T17:09:18.000Z - Created

feat-4 created from issue #4 and the TSK 8c408671 handoff ("CiGateCi v1.1.0 - betterleaks secret scan, supply-chain gates and gate documentation"), extended by the owner with the documentation, translation and drift-check requirements. The plan covers the betterleaks switch, one TXT per public recipe, the catalog SET, the generated README with its check gate, the DE/FR translations of every i18n-eligible document (including the TSK handoff; the feat-1 README is excluded - feat documents are always English), the WARN-style check-translations recipe with a CI job, the verify-tools recipe, and the v1.1.0 release. The supply-chain items are deferred to v1.2.0 with vuln-scan as an opt-in gate (D20). The open TSK decisions are confirmed and recorded as D15-D20.

### Decisions Made

<!-- Newest entry first -- prepend new entries directly below this comment. -->

#### 2026-12-27T17:09:18.000Z - D20: v1.1.0 bundling; supply chain deferred, vuln-scan opt-in

The owner bundles betterleaks + documentation + verify-tools into v1.1.0; the supply-chain items (SBOM, vuln-scan, license-check) move to v1.2.0, where vuln-scan is an opt-in gate - the mandatory set stays offline and universal - and the contracts/architecture packs stay deferred (D5 precedent). Rationale: the documentation work is the owner's priority and is already large; the supply-chain scope was unresolved in the handoff.

#### 2026-12-27T17:09:18.000Z - D19: The translation drift check WARNs

check-translations exits 0 and prints WARN lines for structural drift, staleness and missing variants; --strict exits 1. The CI job runs the plain recipe (check-workflows forbids arguments), so drift is visible on every PR without blocking it. Owner decision: WARN, not a blocking gate.

#### 2026-12-27T17:09:18.000Z - D18: The README is a generated TXT, copied in full

The README content lives in one SpecMgr TXT; make-readme copies the en/de/fr variants byte-identically - frontmatter, body and Updates included - to README.md, README.de.md and README.fr.md; the check-readme gate enforces the copy. Owner decision: start with the full copy (the simplest rule, README equals document minus nothing); GitHub renders the frontmatter as raw text, an accepted trade-off - stripping it later is a contained transform change shared by build and check. The do-not-edit note lives as an HTML comment inside the TXT body because appending a footer would break byte-identity.

#### 2026-12-27T17:09:18.000Z - D17: The catalog is a SET

The catalog document is a specmgr SET: its Items carry one typed TXT reference per recipe (machine-resolvable, validated), and its Description carries "how to add a gate" and the check-standard deviations/refresh flow. It is created after the recipe TXTs so the Items can reference their uuids. Owner question, answered in favour of the SET over a free-form TXT: the catalog exists to index artifacts.

#### 2026-12-27T17:09:18.000Z - D16: One TXT per public recipe

Every public just recipe gets exactly one TXT under docs/txt - gates and non-gates alike (lint-python, test-gates, make-manifest, release, default included) - and every recipe added later gets one. Owner decision; it supersedes the handoff's single catalog-TXT item (the catalog's remaining content moves to the SET, D17). The cost is stated: each recipe means three documents (en/de/fr) plus tests.

#### 2026-12-27T17:09:18.000Z - D15: betterleaks replaces gitleaks

The secret scan switches from the feature-frozen gitleaks to betterleaks v2 (by the gitleaks author, Aikido-funded): a digest-pinned container, offline detection mode (--redact, exit 1 on a finding, no -v/--validate), cosign verification at pin-set time (owner step, network; the gate stays offline). This repo runs no scanner config, so the switch is cheap; the estate briefly runs betterleaks v1 (LlmOps feat-135 via MegaLinter) and v2 side by side. Confirmed by the owner 2026-12-27 (the handoff proposed it).

### Related PRs / Commits

- Issue #4 (this repository): the tracker of this feature.
- TSK 8c408671-d0ee-4db7-bc97-a407203ee2d0: the handoff, merged via PR #3.
- feat-1-ci-gate-standard / PR #2: the predecessor (decisions D1-D14).

### More Information

- The handoff TSK under docs/tsk/en/8c/ - its checkboxes track this feature's progress; the supply-chain items stay unticked and move to v1.2.0.
- The owner requirements of 2026-12-27: every public recipe gets a TXT; DE+FR for every document including the TSK handoff; the drift check WARNs and runs in CI; the README is a full-copy build with a dedicated sync gate.
- specmgr 0.40.0 (the pinned version) packages the de/fr heading tables and check_translation_drift; no version bump is needed for the translation work.
