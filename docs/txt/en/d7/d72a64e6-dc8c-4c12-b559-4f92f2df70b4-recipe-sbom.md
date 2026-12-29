---
classification: null
created: '2026-12-29T09:30:12.088+01:00'
id: d72a64e6-dc8c-4c12-b559-4f92f2df70b4
status: draft
type: txt
updated: '2026-12-29T09:30:12.088+01:00'
version: 1.0.0
---

# Recipe sbom

Purpose: the SBOM builder of the supply-chain trio (feat-6-gate-improvement-1-2-0, task
120.100; REQ-002): it makes the CycloneDX SBOM files of the repository into build/sbom/
(the SpecMgrDemo output convention build/sbom/*.cdx.json). One SBOM per language pack the
repository carries; the detection reads the manifests at the root (the SpecMgrDemo model):
python (pyproject.toml or uv.lock) and js-ts (package.json) via cdxgen (the npm package
@cyclonedx/cdxgen, the pinned CDXGEN_VERSION, installed into build/tools/cdxgen with npm,
license-compliance profile, the venv selectors taken away); java (pom.xml) via the Maven
Wrapper with the pinned cyclonedx-maven-plugin (CYCLONEDX_MAVEN_PLUGIN_VERSION; the wrapper
pins Maven, the machine Maven is never used). A repository without a manifest gets one valid
SBOM with `components: []` (project.cdx.json, the SpecMgrDemo convention). The script
deletes the old *.cdx.json files first, so no old file can pass for the new one. This is a
builder, not a gate: the vuln-scan and license-check gates read the files (sbom is their
prerequisite in the justfile; it has no CI job of its own).

## Command

```text
just sbom
```

The recipe runs the builder script `tools/gates/sbom.py` with `uv run --frozen python`.

## Parameters

None through the recipe. The script accepts `--root DIR` (the tests use fixture trees).

## Exit codes

- 0: the SBOM files are made (one per detected pack, or the empty SBOM).
- 1: not used - the builder has no findings state; a failed run is an operational error.
- 2: an operational error - a manifest without its tool or its pin (cdxgen, the npm
  install, CYCLONEDX_MAVEN_PLUGIN_VERSION), or a failed run.

## Findings and fix

The builder has no findings; a stop names the missing tool or pin. The fix: wire the tool
of the pack (the pack READMEs document the install paths - packs/java for the
cyclonedx-maven-plugin, packs/js-ts and packs/python for cdxgen) and re-run. The network is
needed for the first cdxgen run (the license-compliance profile asks the registries).

## CI job mapping

No CI job of its own - the builder of the vuln-scan and license-check gates (the two gates
have sbom as their prerequisite in the justfile; their CI jobs run it with them).

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Updates

<!-- Newest entry first -- prepend new entries directly below this comment. -->

### 2026-12-29 08:29:54.927+00:00 - Created

The recipe TXT of the `sbom` builder (feat-6, REQ-002): purpose, command, parameters, exit codes, finding interpretation and fix, CI job mapping.
