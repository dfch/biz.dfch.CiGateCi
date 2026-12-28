---
classification: null
created: '2026-12-28T18:54:25.770+01:00'
id: 56e9b389-be88-4dac-ae4e-a0cf642df626
status: draft
type: tsk
updated: '2026-12-28T18:54:25.770+01:00'
version: 1.0.0
---

# CiGateCi v1.2.0 - supply-chain gates and gate hardening

<!-- Context: the v1.2.0 work package for the CI gate standard, seeded at the feat-4
close-out (2026-12-28). It carries (a) the supply-chain items deferred from the v1.1.0
handoff TSK 8c408671-d0ee-4db7-bc97-a407203ee2d0 (items 6-8) by decision D20 of
feat-4-v1-1-0-betterleaks-gate-documentation, (b) the hardening findings the three feat-4
reviews left open as non-blocking, and (c) the follow-up to dfch/biz.dfch.SpecMgr issue
#349 (the ss spelling in the de heading table). v1.1.0 is released (tag v1.1.0, the GitHub
release with the manifest asset); the mandatory gate set is unchanged. The owner confirms
the open scope decisions before the supply-chain items. -->

- [ ] Confirm the open scope decisions with the owner before the supply-chain items: the vuln-scan opt-in model is decided (D20) - confirm the v1.2.0 bundling and whether the contracts and architecture packs join now or stay deferred (D5 precedent)
- [ ] Add SBOM generation to the language packs (java: cyclonedx-maven-plugin; js-ts and python: cdxgen) - TSK 8c408671 item 6
- [ ] Add the vuln-scan gate running OSV-Scanner over the SBOM with a baseline level-gate (the SpecMgrDemo model) - opt-in per D20; the mandatory set stays offline and universal - TSK 8c408671 item 7
- [ ] Add the optional license-check gate comparing SBOM licences against a permitted-licences list - TSK 8c408671 item 8
- [ ] Harden make-readme: validate all three sources before copying any (the atomic build; review improvement I2 of the third feat-4 review)
- [ ] Add the verify-tools digest-branch tests (tag resolves with a matching digest, no RepoDigests, a differing digest; the no-Docker and malformed-pin skips are covered - review gap)
- [ ] Make the readme-source marker specific (a colon-terminated token or structured source metadata) and report the offending file paths on ambiguity (review code smell)
- [ ] Treat invalid UTF-8 in tools/translation-languages.txt as an unreadable config (GateError, exit 2 - the parser catches OSError but not UnicodeDecodeError; review gap)
- [ ] Narrow the drift gate's heading-table probe to ValueError instead of every Exception (an internal resolver or packaging failure should not degrade to an informational skip - review code smell)
- [ ] Reject the source language 'en' in tools/translation-languages.txt (a mandated EN variant is nonsensical - review improvement)
- [ ] Optional: align the make-readme Design Note wording of the feat-4 plan with the implementation contract (the ambiguous source also exits 1) - the feat-4 plan is historical; fold the correction in only if the plan is edited again
- [ ] After specmgr ships the ss spelling in the de heading table (dfch/biz.dfch.SpecMgr issue #349) and a specmgr version bump lands: switch the two retained sharp-s SOP headings ("Sicherheit und Vorsichtsmaßnahmen") in the German translations to ss and re-sync the de variant
- [ ] Release v1.2.0 (just release 1.2.0)

## Recent Updates

<!-- Newest entry first -- prepend new entries directly below this comment. -->

### 2026-12-28T17:52:58.000Z - Created

The v1.2.0 task list, seeded at the feat-4 close-out: the supply-chain items deferred from
TSK 8c408671 (items 6-8) by decision D20, the hardening findings the three feat-4 reviews
left open as non-blocking, and the de.json ss follow-up (dfch/biz.dfch.SpecMgr issue #349).
Nothing is implemented yet - this is the handoff for a future agent.
