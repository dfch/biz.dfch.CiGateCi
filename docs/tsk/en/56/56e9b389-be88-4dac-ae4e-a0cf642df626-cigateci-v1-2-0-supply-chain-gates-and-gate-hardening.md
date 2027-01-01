---
classification: null
created: '2026-12-28T18:54:25.770+01:00'
id: 56e9b389-be88-4dac-ae4e-a0cf642df626
status: done
type: tsk
updated: '2027-01-01T00:01:35.195+01:00'
version: 1.0.0
---

# CiGateCi v1.2.0 - supply-chain gates and gate hardening

<!-- Context: the v1.2.0 work package for the CI gate standard, seeded at the feat-4
close-out (2026-12-28). It carries (a) the supply-chain items deferred from the v1.1.0
handoff TSK 8c408671-d0ee-4db7-bc97-a407203ee2d0 (items 6-8) by decision D20 of
feat-4-v1-1-0-betterleaks-gate-documentation, (b) the hardening findings the three feat-4
reviews left open as non-blocking, (c) the follow-up to dfch/biz.dfch.SpecMgr issue
#349 (the ss spelling in the de heading table), and (d) the gate expansion the owner
confirmed on 2026-12-28 (diagrams, check-branch-flow, the per-pack build/format/test gates
and the optional Tier 2 items). v1.1.0 is released (tag v1.1.0, the GitHub release with the
manifest asset); the mandatory gate set is unchanged. The owner confirms the open scope
decisions before the supply-chain items. The dead-code gate joined the scope by owner
decision on 2026-12-28: blocking by default, per-pack tooling, SQL deferred - the dead-code
items below carry the decisions. -->

- [x] Confirm the open scope decisions with the owner before the supply-chain items: the vuln-scan opt-in model is decided (D20) - confirm the v1.2.0 bundling and whether the contracts and architecture packs join now or stay deferred (D5 precedent)
- [x] Add SBOM generation to the language packs (java: cyclonedx-maven-plugin; js-ts and python: cdxgen) - TSK 8c408671 item 6
- [x] Add the vuln-scan gate running OSV-Scanner over the SBOM with a baseline level-gate (the SpecMgrDemo model) - opt-in per D20; the mandatory set stays offline and universal - TSK 8c408671 item 7
- [x] Add the optional license-check gate comparing SBOM licences against a permitted-licences list - TSK 8c408671 item 8
- [x] Add the dead-code gate: one just recipe and one CI job; the gate script tools/gates/dead_code.py detects the languages of the consuming repository and runs the configured per-pack tool - python: vulture (the SpecMgr precedent), dotnet: roe dead-code, java: the PMD unusedcode ruleset, js-ts: knip, lua: luacheck; SQL deferred - no viable tooling
- [x] Make the dead-code gate blocking by default (exit 1 on a finding, no WARN mode): a consuming repository removes a finding only through explicit configuration - a per-pack whitelist/suppression (packs/python/deadcode-whitelist, the roe.json entry points and ignore globs, the knip.json ignores, the PMD suppressions); the gate tests follow the test-gates pattern (good and bad examples under tests/)
- [x] Pin the dead-code tools in tools/versions.env (VULTURE_VERSION, ROE_VERSION, PMD_VERSION, KNIP_VERSION, LUACHECK_VERSION) and extend check-pins; every install path follows the standard's pinning rules (a pinned uvx version, a pinned dotnet tool manifest, a pinned npm package version, a digest-pinned container or a checksummed download)
- [x] Document the dead-code gate: the recipe TXT (en/de/fr), the catalog SET entry and the README TXT variants; the per-pack suppression model and the SQL deferral go into the recipe documentation
- [x] Add the diagrams gate: one just recipe and one CI job; the gate script renders diagrams/**/*.puml offline in the pinned PlantUML container (PLANTUML_IMAGE digest in tools/versions.env), compares the result with the committed SVGs and fails on a stale or an orphaned SVG; a repository without diagrams exits 0; render-diagrams is the builder, not a gate (the GraphMgr and SpecVwr precedent)
- [x] Add the check-branch-flow gate: one just recipe and one pull_request_target CI job; a pull request into main must come from a release/* branch of this repository; it fails closed (exit 2) without the event context or GITHUB_TOKEN and passes for other events and for a local run (the GraphMgr precedent)
- [x] Add the per-pack build, format and test gates for the dotnet, java and js-ts packs - the GraphMgr dotnet trio as the model (format-dotnet: dotnet format --verify-no-changes after a locked restore; build: locked restore, Release, warnings as errors; test-unit), with the toolchain each pack documents; python stays on lint-python and test-gates
- [x] Add the optional coverage gate per pack (the SpecMgrDemo report-first model: no threshold at adoption, the threshold set from the measured baseline; JaCoCo for java, Vitest v8 for js-ts, coverage.py for python, coverlet for dotnet)
- [x] Add the optional property-test recipes per pack (the SpecMgrDemo model: jqwik for java, fast-check for js-ts)
- [x] Add the optional breaking-changes gate (oasdiff against the OpenAPI contract; only for a consuming repository that carries a contract - the SpecMgrDemo model)
- [x] Add the optional mutation-test recipes per pack (the SpecMgrDemo model: PIT for java, Stryker for js-ts; nightly or manual cadence, not a per-PR gate)
- [x] Fold the NOTICE and license-attribution check into the license-check direction (the SpecMgr model: the NOTICE lists the direct runtime dependencies; for the AGPL-family repositories)
- [x] Extend commit-check with the optional SpecVwr rules (the feature id as the commit scope; no Co-authored-by trailer for AI assistants)
- [x] Keep the REUSE annotation scope on the files that cannot carry a header: the packs/** annotation narrows to the pack READMEs when a pack carries a gate script (the script gets an own SPDX header); the reuse-lint recipe documentation records the rule - reuse lint stays the per-file licence check, the SPDX listing (reuse spdx) stays a release artifact
- [x] Document the new gates: the recipe TXTs (en/de/fr), the catalog SET entries and the README TXT variants for the diagrams and check-branch-flow gates, the per-pack build/format/test gates and the adopted optional gates; every new gate script follows the test-gates pattern
- [x] Harden make-readme: validate all three sources before copying any (the atomic build; review improvement I2 of the third feat-4 review)
- [x] Add the verify-tools digest-branch tests (tag resolves with a matching digest, no RepoDigests, a differing digest; the no-Docker and malformed-pin skips are covered - review gap)
- [x] Make the readme-source marker specific (a colon-terminated token or structured source metadata) and report the offending file paths on ambiguity (review code smell)
- [x] Treat invalid UTF-8 in tools/translation-languages.txt as an unreadable config (GateError, exit 2 - the parser catches OSError but not UnicodeDecodeError; review gap)
- [x] Narrow the drift gate's heading-table probe to ValueError instead of every Exception (an internal resolver or packaging failure should not degrade to an informational skip - review code smell)
- [x] Reject the source language 'en' in tools/translation-languages.txt (a mandated EN variant is nonsensical - review improvement)
- [ ] Optional: align the make-readme Design Note wording of the feat-4 plan with the implementation contract (the ambiguous source also exits 1) - the feat-4 plan is historical; fold the correction in only if the plan is edited again
- [x] After specmgr ships the ss spelling in the de heading table (dfch/biz.dfch.SpecMgr issue #349) and a specmgr version bump lands: switch the two retained sharp-s SOP headings ("Sicherheit und Vorsichtsmaßnahmen") in the German translations to ss and re-sync the de variant
- [x] Release v1.2.0 (just release 1.2.0)

## Recent Updates

<!-- Newest entry first -- prepend new entries directly below this comment. -->

### 2026-12-31T23:01:26.000Z - The de ss heading re-sync done (specmgr 0.42.0)

specmgr 0.42.0 ships the ss spelling in the de heading table (dfch/biz.dfch.SpecMgr issue #349); it also drops the sharp-s key, so the two de SOP headings no longer parsed and were switched to "Sicherheit und Vorsichtsmassnahmen" directly in the files (specmgr cannot edit an unparseable document). The pin SPECMGR_VERSION moved from 0.40.0 to 0.42.0 (tools/versions.env, the tool-versions and verify-tools TXTs in en/de/fr, the two verified-version comments in the gate scripts, re-verified on 0.42.0). The remaining sharp-s words of the de documents (gemäss, ausser, Mass, standardmässig, schliesst, ausserhalb) were switched to ss and README.de.md rebuilt. The ss re-sync item is ticked in en/de/fr. Gates green: validate (156 linted, 0 failed), check-pins, check-translation-drift --strict and check-translation-coverage --strict (0 findings), check-readme, verify-tools (9 match), test-gates (477 passed).

### 2026-12-29T21:29:38.979Z - Closed out: v1.2.0 released, feature done

The v1.2.0 release landed: the release commit 4d32bb4 (the manifest standard_version 1.2.0, 42 files; tools/standard.env STANDARD_VERSION=1.2.0, the pin f336385574059ecc6944d45c4b64b17cd1ba6ec7d946ff4fd5227b66a7c320a5), the tag v1.2.0 pushed, the GitHub release published (https://github.com/dfch/biz.dfch.CiGateCi/releases/tag/v1.2.0) with the standard-manifest.json asset; the CHANGELOG retitle rode task 900.130 (c90b8ca). The feature is done: feat-6-gate-improvement-1-2-0 status done; issue #6 closes with it (the feat-4 precedent: "issue #4 closes with this feature"); PR #7 merged (3435189). The last item (Release v1.2.0) is ticked in en/de/fr (marker-only). The two remaining items stay UNticked and are documented here: the optional Design-Note item is out of scope (the feat-4 plan is historical - the plan's out-of-scope list; the correction folds in only if that plan is edited again), and the ss re-sync is conditional (task 900.120: it rides whenever the SpecMgr #349 upstream + the specmgr bump land). The ACC-014 gate-run repeat at the finished tree (the full local gate matrix, every one exit 0): the mandatory nine (validate: 156 tracked Markdown files, linted=156 failed=0; commit-check: checked: 0, failed: 0 - the empty range of dev at origin/dev; check-pins: failed: 0, the 26 required keys; check-sudo: checked: 58 files, failed: 0; check-workflows: actionlint exit 0; workflow-scan: no findings (1 ignored, 35 suppressed); secret-scan: no leaks; reuse-lint: compliant with REUSE 3.3; check-standard: standard 1.2.0, 42 files, 0 drifted, 0 unlisted, 0 pin problems) and the 31 repository-local runs (lint-python: all checks passed; test-gates: 477 passed, 0 failed, 0 skipped; dead-code: PASS; diagrams: vacuous; check-branch-flow: local pass; sbom: PASS (1 pack: python); vuln-scan: PASS (0 findings, the real scan); license-check: PASS (11 components); coverage-python: PASS report-first, line coverage 90.19 %; coverage-java/coverage-js-ts/coverage-dotnet: vacuous; breaking-changes: vacuous PASS (no contract); property-test-java/property-test-js-ts/mutation-java/mutation-js-ts: vacuous; the nine trio recipes format/build/test for dotnet/java/js-ts: vacuous; check-translation-drift --strict: 51 EN documents, 2 languages, 102 pairs, 0 findings; check-translation-coverage --strict: 0 findings; make-readme: all 3 READMEs built; check-readme: byte-identical; verify-tools: 9 keys, 9 match). The TSK status is done.

### 2026-12-28T21:17:28.000Z - Gate-expansion scope added

The owner confirmed (2026-12-28): the Tier 1 gates (diagrams, check-branch-flow, the
per-pack build/format/test gates) and the optional Tier 2 gates (coverage, property tests,
breaking-changes, mutation, the NOTICE check, the commit-check rules) join the v1.2.0
scope. Added the eleven gate-expansion items; the SPDX question resolved: reuse-lint
already enforces the per-file licence information, the REUSE annotation scope stays on the
files that cannot carry a header, and the SPDX listing stays a release artifact.

### 2026-12-28T21:07:03.000Z - Dead-code scope added

The owner confirmed the dead-code scope (2026-12-28): the gate joins v1.2.0, blocking by
default with explicit per-pack whitelists, SQL deferred. Added the four dead-code items -
the gate with its per-pack tooling (python: vulture, dotnet: roe, java: PMD unusedcode,
js-ts: knip, lua: luacheck), the blocking/whitelist semantics with the test-gates tests,
the versions.env pins with check-pins, and the documentation.

### 2026-12-28T17:52:58.000Z - Created

The v1.2.0 task list, seeded at the feat-4 close-out: the supply-chain items deferred from
TSK 8c408671 (items 6-8) by decision D20, the hardening findings the three feat-4 reviews
left open as non-blocking, and the de.json ss follow-up (dfch/biz.dfch.SpecMgr issue #349).
Nothing is implemented yet - this is the handoff for a future agent.
