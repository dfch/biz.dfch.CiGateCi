---
classification: null
created: '2026-12-27T18:09:44.873+01:00'
id: feat-4-v1-1-0-betterleaks-gate-documentation
status: planning
type: feat
updated: '2026-12-27T19:07:09.027+01:00'
version: 1.0.0
---

# Feature: v1.1.0 Betterleaks Secret Scan, Gate Documentation and Translations

## Plan

### Overview

The v1.1.0 release of the CI gate standard. It replaces the feature-frozen gitleaks with betterleaks v2 as the secret scan (decision D15, confirmed by the owner), closes the documentation gap the handoff TSK named (one TXT per public just recipe, a catalog SET, and a README generated from a SpecMgr TXT with a byte-identical copy and a check gate), delivers DE and FR translations of every i18n-eligible SpecMgr document, and adds the four recipes the work requires: check-translations and verify-tools (owner and TSK requirements) and make-readme and check-readme (the README mechanism, plan-derived). The supply-chain items of the handoff (SBOM, vuln-scan, license-check) and the contracts/architecture packs are deferred to v1.2.0 by the owner (decision D20). Source: TSK 8c408671-d0ee-4db7-bc97-a407203ee2d0 and the owner requirements of 2026-12-27.

### Requirements

- REQ-001: The secret-scan gate runs betterleaks v2 in offline detection mode from a digest-pinned container: BETTERLEAKS_IMAGE replaces GITLEAKS_IMAGE in tools/versions.env, the scan uses --redact and exits 1 on a finding, and never sends credentials to providers (no -v/--validate); check-pins requires the new key; the cosign signature is verified once at pin-set time (owner step, network) and recorded in the version-table TXT.
- REQ-002: Every public just recipe has exactly one TXT under docs/txt covering purpose, command, parameters, exit codes (0/1/2), finding interpretation and fix, and the CI job mapping; every recipe added later gets one too.
- REQ-003: One catalog SET indexes every recipe TXT (Items as typed cross-references) and carries the "how to add a gate" and the check-standard deviations/refresh flow content.
- REQ-004: The README content lives in one SpecMgr TXT; make-readme produces README.md, README.de.md and README.fr.md as byte-identical full copies (frontmatter, body and Updates included, decision D18) of the en/de/fr variants; the check-readme gate fails when any of the three differs from its variant.
- REQ-005: Every i18n-eligible SpecMgr document of this repository (SOP, TXT, TSK, SET; feat documents are excluded - they are always English) has de and fr variants created through the specmgr MCP: same id, EN source untouched, headings validated through the packaged de/fr tables.
- REQ-006: A check-translations recipe reports WARN lines for translation drift (structural or stale, via the specmgr check_translation_drift) and for missing variants, exits 0 in WARN mode and 1 with --strict; a CI job runs the plain recipe (check-workflows forbids arguments in run steps).
- REQ-007: A verify-tools recipe compares every installed tool version observable on the machine against tools/versions.env; a tool that is not installed is reported and skipped, a mismatch is a finding (exit 1); a CI job runs it after setup, proving end to end the two pins the setup action installs (uv and just - the action installs no other tool).
- REQ-008: Every gate of the local gate run stays green on this repository: the mandatory set plus lint-python, test-gates, check-translations and check-readme - the same list as ACC-008. verify-tools is a diagnostic recipe with environment-dependent results, not part of that run; it proves itself as its CI job (REQ-007). The standard manifest is regenerated for 1.1.0; v1.1.0 is released with the manifest asset.

### Acceptance Criteria

- [ ] ACC-001: secret-scan passes on the repository and fails on a runtime-built seeded-secret scratch repo; GITLEAKS_IMAGE is gone from versions.env and check-pins passes on BETTERLEAKS_IMAGE.
- [ ] ACC-002: every public recipe of just --summary has exactly one TXT under docs/txt, and just validate (specmgr lint) passes on all documents.
- [ ] ACC-003: the catalog SET resolves: every recipe TXT is listed in its Items, every listed reference resolves to an existing document, and the SET Description carries the how-to-add-a-gate and the check-standard deviations/refresh-flow sections.
- [ ] ACC-004: check-readme passes on the tree; a direct edit of README.md makes it fail; README.de.md and README.fr.md match their variants byte for byte; README.md carries the running-the-gates quickstart and the catalog pointer.
- [ ] ACC-005: every document id under docs/ has de and fr variants (feat excluded); check-translations is silent in WARN mode, exits 0 with --strict on the tree, and --strict exits 1 on a deliberately stale variant (fixture).
- [ ] ACC-006: the CI jobs check-translations, verify-tools and check-readme pass; verify-tools in CI confirms uv and just (the setup action's tools) equal versions.env.
- [ ] ACC-007: the tag v1.1.0 and the GitHub release exist with the manifest asset; tools/standard.env marks 1.1.0; the TSK 8c408671 checkboxes for the delivered items are ticked.
- [ ] ACC-008: the full local gate run - the mandatory nine plus lint-python, test-gates, check-translations and check-readme - is green on the repository at the feat-4 tip.

### Scope

#### Included

- The betterleaks switch: versions.env, secret_scan.py, check_pins.py and its test fixture, the justfile secret-scan comment, the test_wrappers docstring, the seeded-secret test, and the EN updates of the version-table TXT (TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1) and the CI Gate Standard SOP (SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0).
- The per-recipe TXTs for every public recipe and the catalog SET.
- The README TXT, the make-readme build recipe, the check-readme gate, the generated README.md, README.de.md and README.fr.md, and their REUSE.toml annotations.
- The DE and FR variants of every i18n-eligible document, including the TSK handoff.
- The check-translations and verify-tools recipes/gates with their CI jobs; the "running the gates" quickstart in the README.
- The manifest regeneration, the v1.1.0 release, and the TSK checkbox updates (ticks in the completing phase; the final two ticks and the variant re-sync in the close-out).

#### Explicitly Out Of Scope

- The supply-chain gates (SBOM, vuln-scan, license-check): v1.2.0, decision D20.
- The contracts and architecture packs: deferred, decision D20 (D5 precedent).
- Migration of the consuming repositories (SpecMgr, GraphMgr, SpecMgrDemo): their own features; SpecMgrDemo's gitleaks config conversion happens at its migration.
- The betterleaks v1-to-v2 move in LlmOps feat-135: that repository's own work (its PR #10082 is pending).
- A human review of the DE/FR translation quality: an owner step, not a gate.
- A change to the mandatory gate set: it stays the nine gates of feat-1 REQ-005; the new gates are optional and repo-local.

### Dependencies

#### Depends On

- FEAT feat-1-ci-gate-standard (done): the skeleton, the standard and the marker.
- Issue #4: the tracker of this feature (its number drives the feat folder, decision D3 of FEAT feat-1-ci-gate-standard).

#### Blocks

- v1.2.0: the supply-chain scope settles with the owner answers of this feature.
- The estate-wide betterleaks alignment: consuming repos switch at their migration or refresh.

### Design Notes

betterleaks: the digest pin stays the gate-level control; cosign verification needs network (keyless) and is therefore an owner step at pin-set time, recorded in the version-table TXT - the gate stays offline. The exact v2.0.3 image path, CLI flags and cosign identity are verified against the real release before the pin (the handoff's claims are treated as claims). The estate briefly runs betterleaks v1 (LlmOps feat-135 via MegaLinter) and v2 side by side; the SOP notes the split so nobody "fixes" it.

Seeded-secret fixture: a fixture file with a secret must never be committed (the repo's own secret-scan scans the history), so the test builds a scratch repo at runtime - under the test's temporary directory, never inside the working tree (reuse_lint lists the files of untracked folders too, so an in-tree scratch repo would break reuse-lint and could perturb check-standard and secret-scan) - and removes it afterwards; secret_scan.py gains a --root DIR seam (the check_standard.py pattern) and a Docker skip marker keeps the offline test suite intact.

gitleaks sweep: the switch updates every live mention - versions.env, check_pins.py (REQUIRED_KEYS) and tests/test_check_pins.py (fixture), secret_scan.py (docstring and key), the justfile secret-scan comment, the tests/test_wrappers.py docstring, SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0 and TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1. Historical records stay untouched: the feat-1 and feat-4 documents, the TSK body, the CHANGELOG.

Per-recipe TXTs: the inventory at ship time is 18 recipe TXTs - the 14 public recipes of the current justfile (default, validate, commit-check, check-pins, check-sudo, check-workflows, workflow-scan, secret-scan, reuse-lint, check-standard, lint-python, test-gates, make-manifest, release) plus the 4 new ones (check-translations, verify-tools, make-readme, check-readme); with the 4 existing documents (SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0, SOP acf6bf2c-3863-4884-b951-fc65b509c10d, TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1, TSK 8c408671-d0ee-4db7-bc97-a407203ee2d0), the README TXT and the catalog SET that is 24 ids and 72 files across en/de/fr (feat documents excluded). Created through the specmgr MCP so the validate gate lints them; the catalog SET is created last because its Items reference the TXT uuids; in the de/fr SET variants the Items keep the TAG-uuid-title shape (the uuid is never translated) - verified at creation. The SET's Items index the recipe TXTs only; the version-table TXT and the two SOPs are cited from the README and the SET Description (typed references), not from Items.

README: the TXT is the source of truth; the build is a byte-identical full copy (owner decision D18 - start with the full copy; GitHub renders the frontmatter as raw text, an accepted trade-off, and stripping it later is a contained transform change shared by build and check). A generated-from/do-not-edit note cannot be appended (that would break byte-identity) and lives instead as an HTML comment inside the TXT body. make-readme and check-readme are optional gates: the mandatory set is unchanged. Contracts: make-readme exits 0 when every variant file exists and was copied and 1 when a variant TXT is missing; check-readme exits 0 when all three READMEs byte-match their variants, 1 on a mismatch or a missing copy, and 2 when a source TXT cannot be read. The generated README.de.md and README.fr.md get REUSE.toml annotations: the byte-identical copies cannot carry an SPDX header the TXT body does not, and REUSE.toml is the mechanism README.md already uses.

check-translations: it enumerates the tracked docs/*/de and docs/*/fr variants and makes one uvx invocation (the validate.py pattern, SPECMGR_VERSION read from versions.env at runtime, never hardcoded) that processes every pair in a single process; it prints WARN lines for structural drift and staleness. The drift tool raises a not-found error when a side is absent - it cannot report a missing variant - so the gate's own enumeration detects absent de/fr files and reports them as coverage WARNs without calling the tool for them. Exit 0 by default; --strict exits 1. The CI job runs the plain recipe, so the warning behaviour lives in the recipe. Like the other testable gates it carries a --root DIR seam (the check_standard.py pattern) so the fixture tests of task 120.150 can point the enumeration at a fixture tree.

verify-tools: it compares every tool it can observe - uv and just (--version), pre-commit (--version), the uvx-resolved reuse and zizmor (--version), the uvx-resolved specmgr (its version lives under the version subcommand - specmgr --version does not exist and exits 2, verified against the pinned 0.40.0), and the digests of container images present in the local Docker (docker image inspect). A tool that is not installed, or an image not pulled, is reported and skipped (the TSK wording is "installed tool versions"); a probe the tool does not support, or that cannot resolve a version, is reported and skipped like an uninstalled tool - only a mismatch exits 1; exit 2 is reserved for an operational failure of the recipe itself (versions.env unreadable). The setup action installs only uv and just (Python comes from uv run), so the CI job proves exactly those two pins end to end; the remaining keys are checked where they resolve - on a dev machine, all of them.

Manifest: the justfile and tools/gates/*.py are manifest-covered (tools/standard-files.txt). The regeneration rides with the phase-end commit that touches them (tasks 110.140 and 120.150 state it), so every phase boundary keeps check-standard green; intermediate commits of a phase either batch the manifest-covered changes or regenerate too. The branch is not CI-gated (pushes to feat-4 trigger no workflow - CI runs on pull requests and dev/main pushes); the PR tip (task 150.120) must be green, and task 150.100 finalises the manifest for the release (the release recipe repeats it at tag time). The mid-feature regenerations record standard_version 0.0.0 (the make-manifest default) until the release recipe writes 1.1.0 - check-standard never reads that field, so it is cosmetic.

TSK lifecycle: the check-boxes of TSK 8c408671-d0ee-4db7-bc97-a407203ee2d0 are ticked in the phase that completes each item - every tick of phases 110-130 happens before phase 140 creates the TSK de/fr variants, so no variant goes stale mid-feature. The final two ticks (the release, all-gates-green) happen in the close-out (task 900.110) together with a re-sync of the TSK de/fr variants (the EN updated bump makes them stale) and a Recent Updates entry; the TSK ends as done. Task 900.110 therefore runs before the task 900.100 review (ACC-007 needs its ticks).

Order of work: code first (betterleaks, recipes, gates), then the English documents (recipe TXTs, SET, README TXT, SOP/TXT updates), then the de/fr translations (a variant requires its EN source), then the README build, then the quality gate, the PR and the release. check-translations is silent only once the translations are complete and every EN document edit after them has been re-synced (task 900.110 is the last one).

### Related Decisions

- D15-D20, recorded under "Decisions Made" below (owner, 2026-12-27).

### Task List

#### Phase 100: Feature plan

- [x] Task 100.100: Create tracking issue #4 with the v1.1.0 scope, the deferred items and the references.
- [x] Task 100.110: Write this feature document from the SpecMgr template, validate it, commit and push to the feat-4 branch.
- [x] Task 100.120: Revise the plan after the refinement review (the REUSE gap, the missing acceptance criteria, the verify-tools contract, the recipe inventory, the scratch-repo location, the gitleaks sweep, the setup-action scope, the README build ordering, the TSK lifecycle, the manifest batching, the typed references).
- [x] Task 100.130: Revise the plan after the second refinement pass (the specmgr version probe, the check-translations test seam, the gate-run reconciliation, the README typed citations, the close-out ordering, the manifest version note).

#### Phase 110: betterleaks switch

- [x] Task 110.100: Set up the worktree (uv sync; pre-commit install) so the local gates run.
- [x] Task 110.110: Verify the betterleaks v2.0.3 facts against the real release (image path, CLI flags, cosign identity) and capture the digest.
- [x] Task 110.120: versions.env: BETTERLEAKS_IMAGE replaces GITLEAKS_IMAGE; check_pins.py REQUIRED_KEYS and the tests/test_check_pins.py fixture follow.
- [x] Task 110.130: secret_scan.py: the betterleaks v2 offline scan (--redact, exit 1 on a finding, no -v/--validate) and the --root seam; the worktree-aware mount and safe.directory stay; the justfile secret-scan comment and the tests/test_wrappers.py docstring lose the gitleaks name.
- [x] Task 110.140: The seeded-secret test: a scratch repo built at runtime under the test tmp dir (outside the working tree, removed afterwards) and a Docker skip marker; secret-scan passes on the repository and fails on the fixture; the phase-end commit regenerates the manifest (standard_version stays 0.0.0 until the release recipe) and the standard.env pin (check-standard green).

#### Phase 120: New recipes and gates

- [ ] Task 120.100: check_translations.py and the check-translations recipe (one uvx call for all pairs; the enumeration reports missing variants; a --root DIR seam for the fixture tests; WARN default, --strict).
- [ ] Task 120.110: The verify-tools recipe and script (the Design Notes contract: installed tools compared, missing tools and unsupported probes reported and skipped, mismatches exit 1; verify each probe command against the pinned tool before wiring it - specmgr answers the version subcommand, not --version).
- [ ] Task 120.120: The make-readme build recipe (byte-identical full copies of the en/de/fr README TXT variants; exit 0/1 per the contract).
- [ ] Task 120.130: The check_readme gate and recipe (the three READMEs byte-match their variants; exit 0/1/2 per the contract).
- [ ] Task 120.135: REUSE.toml: annotate the generated README.de.md and README.fr.md (the copies cannot carry an SPDX header the TXT body does not).
- [ ] Task 120.140: The CI workflow jobs for check-translations, verify-tools and check-readme (one run step each, job id = recipe).
- [ ] Task 120.150: Gate tests with good/bad fixtures for the new scripts (including a stale-variant fixture for --strict); the phase-end commit regenerates the manifest (standard_version stays 0.0.0 until the release recipe) and the standard.env pin.

#### Phase 130: English documentation

- [ ] Task 130.100: The recipe TXTs of the 11 CI-run recipes (the 9 mandatory gates plus lint-python and test-gates): purpose, command, parameters, exit codes 0/1/2, findings and fix, CI job mapping.
- [ ] Task 130.105: The recipe TXTs of the 7 owner-run and new recipes (default, make-manifest, release, check-translations, verify-tools, make-readme, check-readme).
- [ ] Task 130.110: The README TXT (current content, the running-the-gates quickstart, the catalog pointer, typed citations of the version-table TXT and the two SOPs, the do-not-edit HTML comment).
- [ ] Task 130.120: The catalog SET (Items reference the 18 recipe TXTs; Description carries how to add a gate, the deviations/refresh flow, and typed citations of the version-table TXT and the two SOPs).
- [ ] Task 130.130: The EN updates of the version-table TXT (7818b7e6) and the CI Gate Standard SOP (5a8470d9) for betterleaks, including the v1/v2 estate-split note and the cosign pin-set note.
- [ ] Task 130.140: Verify the README TXT validates and its body extracts cleanly under the make-readme rule; the full build runs in task 140.140 (the de/fr variants do not exist yet).

#### Phase 140: Translations

- [ ] Task 140.100: DE variants of the core documents: SOP 5a8470d9, SOP acf6bf2c, TXT 7818b7e6, TSK 8c408671, the README TXT and the catalog SET (same ids, EN untouched).
- [ ] Task 140.110: DE variants of the 18 recipe TXTs.
- [ ] Task 140.120: FR variants of the core documents.
- [ ] Task 140.130: FR variants of the 18 recipe TXTs.
- [ ] Task 140.140: Run make-readme (README.md, README.de.md, README.fr.md); check-readme green; check-translations --strict green.

#### Phase 150: Quality gate and release

- [ ] Task 150.100: Final manifest regeneration for the release (the release recipe repeats it at tag time); standard.env version 1.1.0 and pin.
- [ ] Task 150.110: The full local gate run green (ACC-008); the CHANGELOG entry.
- [ ] Task 150.120: The PR feat-4 to dev; the CI run green.
- [ ] Task 150.130: Owner-run: just release 1.1.0 (manifest, tag, release asset); the gates of ACC-008 green on the repository (TSK item 13).

#### Phase 900: Close-out

- [ ] Task 900.100: Review the feature against the acceptance criteria (after task 900.110 - ACC-007 needs its TSK ticks), close issue #4, set status done.
- [ ] Task 900.110: Tick the final TSK 8c408671 items (v1.1.0 release, all gates green), prepend its Recent Updates entry, re-sync its de/fr variants, set its status to done, and confirm check-translations --strict is green.

## Progress

### Current Status

**As of 2026-12-27 (phase 110 complete)**: the betterleaks switch is implemented and every local gate is green. The worktree is set up (uv sync; pre-commit install, the commit-msg hook shared via the common .git). betterleaks v2.0.3 is verified against the real release before the pin - every handoff claim holds (image, offline scan flags, cosign keyless signature via GitHub Actions) - and is pinned as BETTERLEAKS_IMAGE in tools/versions.env (GITLEAKS_IMAGE gone; check-pins follows); the cosign identity is recorded for the version-table TXT (phase 130). secret_scan.py runs the verified v2 offline git scan (--redact, --exit-code 1, no -v/--validate) with the --root DIR seam; the worktree-aware mount and safe.directory stay. The seeded-secret test builds a scratch repo at runtime under the test tmp dir (removed afterwards) with a Docker skip marker: the gate exits 1 with a redacted finding on the fixture and 0 on a clean repo; secret-scan passes on the repository. The manifest is regenerated (standard_version 0.0.0 until the release recipe) and the standard.env pin updated; check-standard is green. The TSK 8c408671 items 2, 3 and 5 are ticked. Next: phase 120 (the new recipes and gates), then the English documents, the translations, the README, the quality gate and the release.

### Blockers

- No hard blocker. Two prerequisites are owner- and network-dependent: the betterleaks digest capture and cosign verification (tasks 110.110-110.120, prerequisite for the versions.env switch) and the owner-run release (task 150.130). A stall in either shows here.

### Updates

<!-- Newest entry first -- prepend new entries directly below this comment. -->

#### 2026-12-27T18:07:01.000Z - Phase 110: betterleaks switch

Phase 110 complete. The worktree is set up (uv sync; pre-commit install - the commit-msg hook lives in the common .git and is shared across worktrees). betterleaks v2.0.3 was verified against the real release before the pin and every handoff claim holds: ghcr.io/betterleaks/betterleaks:v2.0.3 exists and pulls (multi-arch OCI index, linux/amd64 and linux/arm64), the index digest is sha256:71cbc4c4a4e5778ee99f178c0ddd1cfd5c7df2619c95b159fe3514e0dab27cf3 (captured via docker buildx imagetools inspect; recorded in versions.env as BETTERLEAKS_IMAGE), the CLI offers the offline git scan (`betterleaks git <repo>` with --redact, --no-banner and --exit-code, whose default is already 1), and -v/--validate plus -a/--analyze are the provider-checking modes that must not be used (the gate passes neither). The image is cosign-signed keyless: the signature verifies against the digest (cosign 3.1.7, installed for the check) with OIDC issuer https://token.actions.githubusercontent.com and certificate identity https://github.com/betterleaks/betterleaks/.github/workflows/release.yml@refs/tags/v2.0.3 (Fulcio, sigstore intermediate) - the identity to record in the version-table TXT (phase 130). Empirical checks against the pinned container: a runtime scratch repo with a seeded secret exits 1 with the finding REDACTED (rule generic-api-key), a clean scratch repo exits 0, and a linked worktree whose common dir is mounted at the same path walks the full history through the .git file indirection (a history-only secret is found; no --allow-external-objects needed). Implemented: versions.env BETTERLEAKS_IMAGE replaces GITLEAKS_IMAGE (the comment block above it names no scanner); check_pins.py REQUIRED_KEYS and the tests/test_check_pins.py fixture follow; secret_scan.py runs the verified v2 invocation and gains the --root DIR seam (the check_standard.py pattern, GateError on a bad path), keeping the worktree-aware mount, the read-only repo mount and the safe.directory env; the justfile secret-scan comment and the tests/test_wrappers.py docstring lose the gitleaks name. New test tests/test_secret_scan.py builds the scratch repo at runtime under the test tmp dir (outside the working tree, removed afterwards) with a Docker skip marker that keeps the offline suite intact. The manifest is regenerated (13 files, standard_version 0.0.0 until the release recipe - cosmetic) and the standard.env pin updated; check-standard is green. The TSK 8c408671 items 2, 3 and 5 are ticked (item 4, the TXT/SOP updates, belongs to phase 130; items 6-8 deferred; items 12-13 close-out). Gate run green: lint-python, test-gates (26 passed), secret-scan, check-pins, check-standard, check-sudo, reuse-lint, validate. No deviation from the handoff claims; no new decision (the D-slot stays free).

#### 2026-12-27T17:23:41.000Z - Revised after the second refinement pass

The second pass verified every fix of the first revision (no regressions, the inventory arithmetic and the TSK lifecycle mapping re-confirmed against the live repo, the reference graph clean with 5 resolved references) and found one error, one gap, three discrepancies and two improvements, all fixed here. E1: the verify-tools specmgr probe - specmgr --version does not exist (it exits 2, verified against the pinned 0.40.0); the version lives under the version subcommand, so the Design Notes contract and task 120.110 now name it, and a probe the tool does not support is a reported skip, with exit 2 reserved for an operational failure of the recipe. G1: check_translations gains the stated --root DIR test seam (the check_standard.py pattern) so the stale-variant fixture of tasks 120.100/120.150 is buildable. D1: REQ-008 reconciled with ACC-008 - the local gate run is the mandatory set plus lint-python, test-gates, check-translations and check-readme; verify-tools is a diagnostic recipe checked by its CI job; task 150.130 refers to the gates of ACC-008. D2: the typed citations of the version-table TXT and the two SOPs are added to the README TXT task (130.110), completing the Design Notes sentence. D3: the close-out ordering is stated - task 900.110 runs before the task 900.100 review (ACC-007 needs its TSK ticks). I1: tasks 110.140 and 120.150 note that the mid-feature make-manifest regenerations record standard_version 0.0.0 until the release recipe writes 1.1.0 (cosmetic; check-standard never reads the field). I2: task 120.110 carries the pre-implementation probe fact-check habit that task 110.110 gives betterleaks.

#### 2026-12-27T17:16:07.000Z - Revised after the plan-refinement review

The refinement review found one error, nine gaps and four discrepancies in the first revision; all are fixed here. E1: REUSE.toml annotations for the generated README.de.md and README.fr.md (task 120.135) - without them reuse-lint goes red. G1-G4: acceptance criteria added for the --strict exit-1 path, the full local gate run (new ACC-008), the README quickstart content and the SET Description sections (ACC-003, ACC-004, ACC-005). G5: the verify-tools and make-readme/check-readme exit-code contracts are stated in the Design Notes and referenced by tasks 120.110-120.130. G6: the recipe inventory is stated - 18 recipe TXTs, 24 ids, 72 files. G7: the two owner- and network-dependent prerequisites are recorded under Blockers. G8: the seeded-secret scratch repo is built under the test tmp dir, outside the working tree, and removed. G9: the full gitleaks mention inventory is stated (justfile comment, test_wrappers docstring added to the sweep). D1: REQ-007 and ACC-006 narrowed to what the setup action actually installs - uv and just; the other keys are checked where they resolve. D2: the README build moved after the translations (task 140.140); task 130.140 now verifies the README TXT and its extraction rule only. D3: the TSK checkbox ticks moved into the completing phases, with a close-out re-sync of the TSK de/fr variants and a done end status (task 900.110). D4: the manifest regeneration rides with the phase-end commits (tasks 110.140, 120.150) and is finalised for the release in task 150.100. I1: typed references (TXT/SOP/TSK/FEAT with full ids) make the plan machine-resolvable. I2: the four existing documents are named in Phase 140, including the adoption SOP acf6bf2c. I3/I4: the check-translations invocation mechanism (one uvx call for all pairs) and the missing-variant trap (the gate's enumeration, not the drift tool) are stated. I5: the overview counts the four recipes correctly. I6: the catalog scope decision - Items index the recipe TXTs only. I7: the translation tasks are split by document group (core documents, then recipe TXTs, per language). I8: the TSK end status (done) is stated.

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
- FEAT feat-1-ci-gate-standard / PR #2: the predecessor (decisions D1-D14).

### More Information

- The handoff TSK under docs/tsk/en/8c/ - its checkboxes track this feature's progress; the supply-chain items stay unticked and move to v1.2.0.
- The owner requirements of 2026-12-27: every public recipe gets a TXT; DE+FR for every document including the TSK handoff; the drift check WARNs and runs in CI; the README is a full-copy build with a dedicated sync gate.
- specmgr 0.40.0 (the pinned version) packages the de/fr heading tables and check_translation_drift; no version bump is needed for the translation work.
