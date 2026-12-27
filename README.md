# biz.dfch.CiGateCi

The in-house standard for CI gates, and the self-gating skeleton that
implements it. This repository is its own first adopter: every gate it defines
runs here, in CI and locally, through the same `just` recipe.

The standard is language-agnostic. It gates Java, C++, C#, Python, JS/TS, Lua
and SQL repositories; the CI tools it drives need not be written in the
language of the repository they gate.

## The contract in one paragraph

Every repository has a `justfile` at its root. Every gate is one `just`
recipe. Every CI job runs exactly one `just <recipe>`, and the job id is the
gate name. Gate logic lives in repository scripts under `tools/gates/`, never
in workflow YAML. `tools/versions.env` is the single source of truth for tool
versions, and a `check-pins` gate enforces that every place a version is
repeated agrees with it. Actions are pinned to full commit SHAs, containers by
digest, downloaded binaries by checksum. The CI setup gates itself.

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
| `docs/` | SpecMgr documents only: the standard SOP, the version-table TXT, the adoption SOP |
| `.specmgr/feat/` | The feature plans |

## Adoption

This repository is a GitHub template repository, and `v1.0.0` is the first
released version. A new repository generates from the template and can run the
gates immediately. An existing repository adopts the standard through its own
migration feature; the adoption checklist is the "Adopting the CI Gate Standard"
SOP under `docs/`. Drift is the consuming repository's responsibility: it vendors
the marker manifest of the version it adopted and the blocking `check-standard`
gate detects drift.


## Status

Released: `v1.0.0` (the tag and the GitHub release with the marker manifest).
See `.specmgr/feat/feat-1-ci-gate-standard/README.md` for the plan, the decision
log and the task list, and the adoption SOP under `docs/` for how to adopt.


## License

MIT. See `LICENSE`, `LICENSES/MIT.txt` and `REUSE.toml`.