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

## Adoption

1. Add `package.json` (exact versions) and `pnpm-lock.yaml`; the setup action
   installs Node and pnpm.
2. Copy the recipes into the justfile; add a CI job per recipe.
3. `check-pins` compares `package.json` and the lock file with
   `tools/versions.env`.

## Reference

SpecMgrDemo feat-7-verification-architecture-tools (typecheck, test-unit,
test-e2e, mutation).
