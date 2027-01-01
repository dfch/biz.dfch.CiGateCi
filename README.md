---
classification: null
created: '2026-12-27T20:30:47.684+01:00'
id: 58d81483-dcb0-439b-ac3c-b047dc272131
status: draft
type: txt
updated: '2027-01-01T06:58:24.045+01:00'
version: 1.0.0
---

# biz.dfch.CiGateCi

<!-- readme-source: this file is the source of README.md, README.de.md and README.fr.md.
Do not edit the generated copies; edit this TXT and run `just make-readme` (decision D18). -->

The in-house standard for CI gates, and the self-gating skeleton that implements it. This
repository is its own first adopter: every gate it defines runs here, in CI and locally,
through the same `just` recipe.

The standard is language-agnostic. It gates Java, C++, C#, Python, JS/TS, Lua and SQL
repositories; the CI tools it drives need not be written in the language of the repository
they gate.

## The contract in one paragraph

Every repository has a `justfile` at its root. Every gate is one `just` recipe. Every CI
job runs exactly one `just <recipe>`, and the job id is the gate name. Gate logic lives in
repository scripts under `tools/gates/`, never in workflow YAML. `tools/versions.env` is
the single source of truth for tool versions, and a `check-pins` gate enforces that every
place a version is repeated agrees with it. Actions are pinned to full commit SHAs,
containers by digest, downloaded binaries by checksum. The CI setup gates itself.

## Layout

| Path | Content |
|---|---|
| `justfile` | The canonical gate recipes; one recipe per gate |
| `tools/versions.env` | The single source of truth for tool versions |
| `tools/gates/` | The canonical gate scripts and their tests |
| `tools/standard.env`, `tools/standard-manifest.json` | The marker: adopted standard version and its manifest |
| `packs/` | Language packs: python, dotnet, java, js-ts, sql; lua (reference); cpp (deferred) |
| `.github/workflows/` | The CI: one job per gate |
| `.github/actions/setup/` | The composite setup action (uv + just, pinned) |
| `docs/` | SpecMgr documents only: the two SOPs, the version-table TXT, the TSK, the 44 recipe TXTs, the catalog SET and the README TXT |
| `.specmgr/feat/` | The feature plans |
| `README.md`, `README.de.md`, `README.fr.md` | Generated from the README TXT variants: byte-identical full copies (decision D18) |

## Adoption

This repository is a GitHub template repository, and `v1.0.0` is the first released
version. A new repository generates from the template and can run the gates immediately. An
existing repository adopts the standard through its own migration feature; the adoption
checklist is the "Adopting the CI Gate Standard" SOP under `docs/`. Drift is the consuming
repository's responsibility: it vendors the marker manifest of the version it adopted and
the blocking `check-standard` gate detects drift.

## Running the gates

The local gate run is the mandatory nine - `validate`, `commit-check`, `check-pins`,
`check-sudo`, `check-workflows`, `workflow-scan`, `secret-scan`, `reuse-lint`,
`check-standard` - plus `lint-python`, `test-gates`, `check-translation-drift`,
`check-translation-coverage` and `check-readme`. Install just once (`uv tool install
rust-just==1.60.0`, the pinned JUST_VERSION; CI installs uv and just through the setup
action), then run the recipes from the repository root:

```text
just validate
just commit-check
just check-pins
just check-sudo
just check-workflows
just workflow-scan
just secret-scan
just reuse-lint
just check-standard
just lint-python
just test-gates
just check-translation-drift
just check-translation-coverage
just check-readme
```

Green means exit 0 without findings; CI runs the same recipes, one per job, and the job id
is the gate name. Two readings are special: `check-translation-drift` and
`check-translation-coverage` exit 0 in their default WARN mode - read the WARN lines (they
report translation drift and staleness; missing and orphan variants); and the README
mechanism is a pair - `just make-readme` builds the generated READMEs from the README TXT
variants, `just check-readme` verifies that the committed copies byte-match them.
`verify-tools` is a diagnostic with environment-dependent results (it proves the installed
tool versions against `tools/versions.env`); it is not part of the local run - its CI job
proves it.

The v1.2.0 additions run the same way - one recipe per gate, the job id is the gate name:
`dead-code` (the per-pack dead-code tools, blocking by default), `diagrams` (the committed
SVG renders; a repository without diagrams passes), `check-branch-flow` (a pull request into
main comes from a `release/*` branch; local runs pass), the nine per-pack trio recipes
(`format-`/`build-`/`test-dotnet`, `-java`, `-js-ts`), the four coverage recipes
(`coverage-python`, `coverage-java`, `coverage-js-ts`, `coverage-dotnet` - report-first, no
threshold at adoption) and `breaking-changes` (the OpenAPI contract; only where a contract
exists). A per-pack gate passes vacuously with an informational line when the repository
carries no project of its pack (this repository is python-only). The supply-chain recipes
`sbom` (the builder), `vuln-scan` and `license-check` are opt-in per decision D20 and need
the network; `vuln-scan` and `license-check` are adopted gates with a CI job of their own,
`sbom` is their builder and has none, and `render-diagrams` is the builder of the diagrams
gate. `property-test-java`, `property-test-js-ts`, `mutation-java` and `mutation-js-ts` are
opt-in recipes on a nightly or manual cadence - none of the four has a CI job of its own
(the plan pins their cadence; the adoption and the cadence are per consuming repository).

## Catalog

The per-recipe reference - purpose, command, parameters, exit codes, finding interpretation
and fix, and the CI job mapping of each of the 44 public recipes - is the catalog SET:

SET 45ec586c-36ab-4c44-b2cb-dc7d79ba5bd7: CI Gate Catalog

## Status

Released: `v1.0.0` (the tag and the GitHub release with the marker manifest). `v1.1.0`
carries the betterleaks secret scan, the gate documentation (one TXT per recipe, the
catalog SET, the generated READMEs) and the de/fr translations; it ships the marker
manifest through the owner step `just release 1.1.0` (manifest, tag, GitHub release
asset). From `v1.2.1` on a release takes two owner steps: `just release-prepare
<version>` on a `release/*` branch (manifest, pin, release commit), and after the merge
into `main`, `just release-publish <version>` on `main` (tag, GitHub release asset) - tags
come only from `main`. See `.specmgr/feat/feat-4-v1-1-0-betterleaks-gate-documentation/README.md` for
the plan, the decision log and the task list, and the adoption SOP under `docs/` for how
to adopt.

## License

MIT. See `LICENSE`, `LICENSES/MIT.txt` and `REUSE.toml`.

## Related documents

- SET 45ec586c-36ab-4c44-b2cb-dc7d79ba5bd7: CI Gate Catalog
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions
- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- SOP acf6bf2c-3863-4884-b951-fc65b509c10d: Adopting the CI Gate Standard

## Updates

<!-- Newest entry first -- prepend new entries directly below this comment. -->

### 2026-12-29 09:44:31.185+00:00 - The CI-job sentence of the quickstart

The quickstart sentence "none of the builders and the opt-in recipes has a CI job"
contradicted the preceding sentence (feat-6 review fix round, finding E5): `vuln-scan` and
`license-check` are opt-in AND have CI jobs. The sentence now distinguishes the adopted
supply-chain gates (CI jobs) from the builders (`sbom`, `render-diagrams`, no jobs) and
the property/mutation recipes (nightly or manual cadence, no jobs).

### 2026-12-29 08:34:00.000+00:00 - The v1.2.0 recipe set

The running-the-gates quickstart carries the v1.2.0 gates (the supply-chain trio, dead-code,
diagrams, check-branch-flow, the per-pack trio recipes, the coverage recipes,
breaking-changes and the opt-in property/mutation recipes); the catalog section and the
layout rows count the 44 public recipes (feat-6, task 170.120).

### 2026-12-27 19:31:00.000+00:00 - Created

The README TXT (feat-4, REQ-004; decision D18): the README content of the repository, the
running-the-gates quickstart and the catalog pointer; make-readme copies it byte-identically
to README.md, README.de.md and README.fr.md.
