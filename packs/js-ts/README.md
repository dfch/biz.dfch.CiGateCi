# JS / TS gate pack

Gates for a JavaScript / TypeScript repository (pnpm). Part of the CI gate
standard (biz.dfch.CiGateCi); the core gates stay, this pack adds the JS/TS ones.

## Tools and pins

| Tool | Pin | Source |
|---|---|---|
| Node | 26.13.0 | `NODE_VERSION` + checksum |
| pnpm | 12.16.1 | `PNPM_VERSION` + checksum |
| TypeScript | 5.9.3 | `TYPESCRIPT_VERSION` + integrity |
| Vitest | 5.1.0 | `VITEST_VERSION` + integrity |
| Playwright | 1.65.0 | `PLAYWRIGHT_VERSION` + integrity |
| Stryker (mutation) | 10.1.1 | `STRYKER_VERSION` + integrity |
| cdxgen | 12.9.3 | `CDXGEN_VERSION` (npm package version) |
| knip | 6.59.0 | `KNIP_VERSION` (npm package version; the dead-code gate) |

Exact versions (no ranges) in `package.json`, each with its registry integrity
in `pnpm-lock.yaml`; `check-pins` compares them.

## Gates

```just
# Frozen install from the lock file.
install:
    @pnpm install --frozen-lockfile --ignore-scripts

# Gate: the types check.
typecheck:
    @pnpm tsc --noEmit --strict

# Test: the unit tests.
test-unit:
    @pnpm vitest run
```

## Supply chain: SBOM generation (feat-6, phase 120)

The standard `sbom` recipe (tools/gates/sbom.py) makes the SBOM of the js-ts pack: it
detects `package.json` at the root and runs cdxgen (the npm package
`@cyclonedx/cdxgen`, pinned as `CDXGEN_VERSION` of tools/versions.env - the pinning
rule: a pinned npm package version; the builder installs it into `build/tools/cdxgen`
with npm) with `--type js` and the license-compliance profile. The result is
`build/sbom/js-ts.cdx.json`. Run it with `pnpm-lock.yaml` present: cdxgen reads the
lock file and makes the SBOM of the locked tree (no installation happens; the builder
passes `--no-install-deps`).

```just
# Make the SBOM files (CycloneDX) into build/sbom/ (the js-ts pack via cdxgen).
# Not a gate: the builder of the two gates below.
sbom:
    @uv run --frozen python tools/gates/sbom.py

# Gate: the known vulnerabilities (OSV-Scanner over the SBOM; opt-in per D20).
vuln-scan: sbom
    @uv run --frozen python tools/gates/vuln_scan.py

# Gate: the SBOM licences against the permitted-licences list (opt-in per D20).
license-check: sbom
    @uv run --frozen python tools/gates/license_check.py
```

The SBOM feeds the two opt-in supply-chain gates (vuln-scan, license-check); a
consuming repository enables them in its own justfile and CI (recipe-only adoption,
the mandatory set stays offline and universal).

## Dead code: the dead-code gate (feat-6, phase 130)

The standard `dead-code` recipe (tools/gates/dead_code.py) is the dead-code gate of
the js-ts pack: it detects `package.json` at the root and runs knip (pinned as
`KNIP_VERSION` of tools/versions.env - the pinning rule: a pinned npm package version,
the cdxgen pattern of phase 120: the gate installs the `knip` npm package into
`build/tools/knip` with npm). The gate is blocking by default: exit 1 on any finding,
no WARN mode.

A finding is removed only through explicit configuration: the `knip.json` config at
the root - the `ignore` globs (and the other knip config fields: `entry`, `project`,
`ignoreDependencies`, ...).

```just
# Gate: the dead code of the repository, per language pack (js-ts: knip).
dead-code:
    @uv run --frozen python tools/gates/dead_code.py
```

One CI job (job id `dead-code`).

## Adoption

1. Add `package.json` (exact versions) and `pnpm-lock.yaml`; the setup action
   installs Node and pnpm.
2. Copy the recipes into the justfile; add a CI job per recipe.
3. `check-pins` compares `package.json` and the lock file with
   `tools/versions.env`.

## Reference

SpecMgrDemo feat-7-verification-architecture-tools (typecheck, test-unit,
test-e2e, mutation).
