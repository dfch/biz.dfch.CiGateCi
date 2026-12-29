# Python gate pack

Gates for a repository whose code is Python. Part of the CI gate standard
(biz.dfch.CiGateCi); the standard's core gates (tools/gates/) are language
agnostic and stay, this pack adds the Python-specific ones.

## Tools and pins

| Tool | Pin | Source |
|---|---|---|
| Python | 3.14.11 | `.python-version`, `PYTHON_VERSION` |
| uv | 0.13.17 | `UV_VERSION` |
| ruff | >=0.17.8,<0.18 | the repo `pyproject.toml` dev group, locked by `uv.lock` |
| pytest | >=9.2.0,<10 | the repo `pyproject.toml` dev group, locked by `uv.lock` |
| license-expression | >=30.4.4,<31 | the repo `pyproject.toml` dev group, locked by `uv.lock` (the license-check gate) |
| cdxgen | 12.9.3 | `CDXGEN_VERSION` (npm package version) |
| vulture | 2.16 | `VULTURE_VERSION` (pinned uvx version; the dead-code gate) |
| coverage.py | 7.18.1 | `COVERAGE_VERSION` (a standard pin of tools/versions.env; the coverage gate runs `uv run --frozen --with coverage==<pin>` in the project environment) |

The tools run through `uv run --frozen`, so the lock file pins them; the
versions above are the reference set (decision D4).

## Gates

```just
# Lint: format and check with ruff.
lint-python:
    @uv run --frozen ruff format --check .
    @uv run --frozen ruff check .

# Test: the suite.
test:
    @uv run --frozen pytest
```

CiGateCi's own `justfile` is the reference implementation (its `lint-python`
and `test-gates` recipes).

## Supply chain: SBOM generation (feat-6, phase 120)

The standard `sbom` recipe (tools/gates/sbom.py) makes the SBOM of the python pack:
it detects `pyproject.toml` (or `uv.lock`) at the root and runs cdxgen (the npm
package `@cyclonedx/cdxgen`, pinned as `CDXGEN_VERSION` of tools/versions.env - the
pinning rule: a pinned npm package version; the builder installs it into
`build/tools/cdxgen` with npm) with `--type python` and the license-compliance
profile. The result is `build/sbom/python.cdx.json`. Run it with `uv.lock` present:
cdxgen reads the lock file and makes the SBOM of the locked tree (no installation
happens; the builder passes `--no-install-deps` and takes the active virtual
environment away, so the SBOM reflects the manifests and the lock file, not the
machine).

```just
# Make the SBOM files (CycloneDX) into build/sbom/ (the python pack via cdxgen).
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
the python pack: it detects `pyproject.toml` (or `uv.lock`) at the root and runs
vulture (the SpecMgr precedent; pinned as `VULTURE_VERSION` of tools/versions.env -
the pinning rule: a pinned uvx version; the gate runs it with
`uvx vulture==<version>`) over the repository with `--min-confidence 60` (the SpecMgr
invocation) and the standard noise exclusions (.venv, build, dist, node_modules, the
caches). The gate is blocking by default: exit 1 on any finding, no WARN mode.

A finding is removed only through explicit configuration: the whitelist
`packs/python/deadcode-whitelist/` (the standard ships it; the *.py files of the
directory are scanned with the repository, and a bare name or attribute reference in
them marks the name as used - the SpecMgr whitelist model). Do not add a name to the
whitelist just to silence a finding: genuine dead code should be deleted.

```just
# Gate: the dead code of the repository, per language pack (python: vulture).
dead-code:
    @uv run --frozen python tools/gates/dead_code.py
```

One CI job (job id `dead-code`). SQL is reported as deferred (no viable tooling);
the gate never fails on it.

## Optional Tier 2: coverage (feat-6, phase 150)

The standard carries the python coverage recipe (REQ-008; decision D26). It is OPT-IN
("adopted per consuming repository"); this repository IS the python pack's reference:
the recipe runs here (the pytest suite under coverage.py, the report in build/coverage/).

```just
# Gate: the coverage report of the python pack, report-first.
coverage-python:
    @uv run --frozen python tools/gates/coverage_python.py
```

`coverage-python` is a per-PR gate (one CI job, job id `coverage-python`): it runs the
repository's pytest suite under coverage.py (`uv run --frozen --with
coverage==<COVERAGE_VERSION>` in the project environment - a pinned tool version run by
uv, NOT uvx: the vulture pattern pins a uvx invocation; the repository's locked pytest
runs under it) and makes the report: `build/coverage/coverage.json` (the
numbers), `build/coverage/html/` (the HTML report) and the terminal numbers. The suite
must be green (a red suite stops the gate). REPORT-FIRST: no threshold at adoption; a
consuming repository sets the threshold from its measured baseline: one line
`python <percent>` in `tools/coverage/thresholds.txt` (the gate compares the line
coverage of the report; the repository's own coverage config narrows the measured
scope).

The exit codes are the house contract: 0 pass, 1 a finding (the suite is red or the
coverage is below the threshold), 2 an operational error (pytest missing, the report
not made, a wrong thresholds file).

## Adoption

1. Add ruff and pytest to the `dev` dependency group; run `uv lock`.
2. Copy the recipes above into the justfile; add a CI job per recipe.
3. Set `pyproject.toml` `[tool.ruff]` (line-length, target-version, include,
   exclude) and `[tool.pytest.ini_options]` (testpaths).

## Reference

biz.dfch.CiGateCi (this repo) and GraphMgr feat-25 (the Python CI tooling).
