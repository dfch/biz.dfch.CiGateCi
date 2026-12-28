---
classification: null
created: '2026-12-27T17:27:03.512+01:00'
id: 8c408671-d0ee-4db7-bc97-a407203ee2d0
status: done
type: tsk
updated: '2026-12-28T18:55:03.741+01:00'
version: 1.0.0
---

# CiGateCi v1.1.0 - betterleaks secret scan, supply-chain gates and gate documentation

<!-- Context: a future agent implements this list; the owner confirms the open
decisions. The standard shipped as v1.0.0 (feat-1-ci-gate-standard, decisions D1-D14).

WHY BETTERLEAKS. gitleaks is feature-frozen (security patches only since 2026-05-21,
no new rules; latest v8.30.1). betterleaks v2.0.3 (stable 2026-12-16, MIT, by the
author of gitleaks, funded by Aikido) is the successor: higher recall (98.6% vs 70.4%
on CredData; 12/12 vs 10/12 in a seeded test), fewer false positives, faster, and an
official cosign-signed container ghcr.io/betterleaks/betterleaks:v2 - which fits the
standard digest-pinned-container model. LlmOps feat-135-offline-code-scanners already
uses betterleaks via MegaLinter v10.2.0. This repo's secret-scan runs gitleaks as a
digest-pinned container, offline (--network none), with no custom config, so the switch
is cheap here; SpecMgrDemo carries a gitleaks.toml + baseline and would need a config
conversion (v2 drops .gitleaks.toml; allowlist becomes prefilter/filter).

SUPPLY CHAIN. The standard has secret-scan (secrets in history) and reuse-lint (file
headers) but nothing for dependency vulnerabilities or dependency licences - the gap
SpecMgrDemo covers (vuln-scan via OSV-Scanner, license-check, sbom). CI has network for
api.osv.dev (unlike feat-135's offline stack, which deliberately excludes SCA).

DOCUMENTATION. There is no per-gate operator reference; the SOP states the standard's
rules, not how to run and interpret each gate.

DECISIONS. D15 (proposed): secret-scan switches to betterleaks v2, called directly (a
digest-pinned container, not via MegaLinter - the standard pins each tool directly), in
offline detection mode (no -v/--validate, which sends credentials to providers), with
--redact and exit 1 on a finding. OPEN for the owner: supply-chain scope (is vuln-scan
mandatory for every repo or an opt-in pack?); optional packs (contracts, architecture)
now or later; bundling (one v1.1.0, or betterleaks + docs first). Note feat-135 is on
betterleaks v1 (MegaLinter 10.2.0 bundles 1.7.3; its move to v2, PR #10082, is pending),
so a brief v1/v2 split across the estate is expected - both are betterleaks.

REFERENCES. feat-1-ci-gate-standard (D1-D14); LlmOps feat-135-offline-code-scanners;
SpecMgrDemo feat-5/6/7/8/9 (vuln-scan, license-check, sbom, verify-tools); betterleaks
v2 migration docs. This list seeds the v1.1.0 work (a future feat-2 or direct
implementation); nothing here is implemented yet. -->

- [x] Confirm the open decisions with the owner before the supply-chain items: whether vuln-scan is mandatory for every repo or an opt-in pack, whether to add the contracts and architecture packs now, and whether to bundle everything into one v1.1.0
- [x] Replace GITLEAKS_IMAGE with a digest-pinned BETTERLEAKS_IMAGE (ghcr.io/betterleaks/betterleaks:v2.0.3, cosign signature verified) in tools/versions.env
- [x] Update tools/gates/secret_scan.py to the betterleaks v2 offline git scan (--redact, exit 1 on a finding, no -v/--validate), keeping the worktree-aware mount and safe.directory
- [x] Update the CI Tool Versions TXT (7818b7e6) and the CI Gate Standard SOP (5a8470d9) for the betterleaks secret scan
- [x] Add a seeded-secret test fixture and confirm secret-scan passes on the repository and fails on the fixture
- [ ] Add SBOM generation to the language packs (java: cyclonedx-maven-plugin; js-ts and python: cdxgen)
- [ ] Add a vuln-scan gate running OSV-Scanner over the SBOM with a baseline level-gate (the SpecMgrDemo model)
- [ ] Add an optional license-check gate comparing SBOM licences against a permitted-licences list
- [x] Add an optional verify-tools recipe checking that installed tool versions equal tools/versions.env
- [x] Write a CI gate catalog TXT under docs/ covering each gate: purpose, command, exit codes (0/1/2), finding interpretation and fix, how to add a gate, and the check-standard deviations and refresh flow
- [x] Add a "running the gates" quickstart and a gate-catalog pointer to the README
- [x] Release v1.1.0 with just release 1.1.0 (manifest bump, tag, GitHub release asset, CHANGELOG, marker)
- [x] Confirm every gate stays green on the repository and the standard's own CI passes

## Recent Updates

<!-- Newest entry first -- prepend new entries directly below this comment. -->

### 2026-12-28T17:52:58.000Z - Closed out with v1.1.0

The v1.1.0 scope is delivered and released. betterleaks v2 replaced gitleaks (items 2-5),
verify-tools landed (item 9), the gate documentation was written in its superseding form -
one TXT per recipe plus the catalog SET (items 10-11, decisions D16/D17) - the owner
confirmed the open decisions (item 1, D15/D20), v1.1.0 is released (item 12: tag v1.1.0 and
the GitHub release with the manifest asset) and every gate is green (item 13: the full local
run at the release tip plus the standard's own CI on dev). Items 6-8 (SBOM, vuln-scan,
license-check) are deferred to v1.2.0 by decision D20 and carried into the v1.2.0 task list,
together with the review hardening findings. The feature that delivered this list is
feat-4-v1-1-0-betterleaks-gate-documentation (done).

### 2026-12-27 16:27:03.390Z - Created

The v1.1.0 task list, handed off for a future agent: replace the feature-frozen gitleaks
secret scan with betterleaks v2 (decision D15, proposed), close the dependency
supply-chain gap (SBOM, vuln-scan, optional license-check), and document the gates (a
catalog TXT + a README quickstart), then release v1.1.0. The recommendations are baked in
as proposed; the supply-chain scope, the optional packs and the bundling are open for the
owner. Nothing is implemented yet - this is the handoff.
