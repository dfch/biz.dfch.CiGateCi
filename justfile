# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

# The one entry point for the gates, locally and in CI (feat-1-ci-gate-standard,
# REQ-001): each gate is one recipe, each CI job runs exactly one `just <recipe>`,
# and the job name is the gate name. The gate scripts are in tools/gates/; the tool
# versions are in tools/versions.env.
#
# Install just once: uv tool install rust-just==1.60.0 (JUST_VERSION).

set shell := ["bash", "-euo", "pipefail", "-c"]

# The gate scripts and their tests write no __pycache__/ into the working tree.
export PYTHONDONTWRITEBYTECODE := "1"

# List the recipes.
default:
    @just --list

# Start a gate script from tools/gates/. Stop if the script does not exist yet, so a
# recipe never passes because its gate is missing (the task that writes it is named).
[private]
_gate script task *args:
    #!/usr/bin/env bash
    set -euo pipefail
    path="tools/gates/{{ script }}"
    if [[ ! -f "${path}" ]]; then
        echo "NOT IMPLEMENTED: ${path} does not exist. Task {{ task }} of feat-1-ci-gate-standard writes it." >&2
        exit 1
    fi
    exec uv run --frozen python "${path}" {{ args }}

# Gate: every tracked specmgr document is valid (specmgr lint).
validate:
    @{{ just_executable() }} _gate validate.py 110.120

# Gate: the commit messages of the range follow Conventional Commits.
commit-check *args:
    @{{ just_executable() }} _gate commit_check.py 110.120 {{ args }}

# Gate: every pin is exact and equal to tools/versions.env.
check-pins:
    @{{ just_executable() }} _gate check_pins.py 110.120

# Gate: no script of the project runs a command with sudo.
check-sudo:
    @{{ just_executable() }} _gate check_sudo.py 110.120

# Gate: the workflows are correct and each job runs one gate.
check-workflows:
    @{{ just_executable() }} _gate check_workflows.py 110.120

# Gate: the workflows have no security findings (zizmor, offline).
workflow-scan:
    @{{ just_executable() }} _gate workflow_scan.py 110.120

# Gate: no secret in the git history (betterleaks, pinned container).
secret-scan:
    @{{ just_executable() }} _gate secret_scan.py 110.120

# Gate: the repository complies with the REUSE Specification 3.3.
reuse-lint:
    @{{ just_executable() }} _gate reuse_lint.py 110.120

# Gate: the copied standard files match the vendored manifest (the marker, REQ-006).
check-standard:
    @{{ just_executable() }} _gate check_standard.py 110.130

# Gate: the document variants have no drift and no staleness (WARN; --strict exits 1, feat-4).
check-translation-drift *args:
    @{{ just_executable() }} _gate check_translation_drift.py 160.110 {{ args }}

# Gate: every EN document has a variant in every mandated language, no orphan variant (feat-4).
check-translation-coverage *args:
    @{{ just_executable() }} _gate check_translation_coverage.py 160.120 {{ args }}

# Supply chain (feat-6-gate-improvement-1-2-0, phase 120; opt-in per decision D20 - the
# mandatory set stays offline and universal; a consuming repository enables the two gates
# in its own justfile and CI, recipe-only adoption).

# Make the SBOM files (CycloneDX) of this repository into build/sbom/ (the python and the
# js-ts packs via cdxgen, the java pack via the cyclonedx-maven-plugin; the SpecMgrDemo
# output convention build/sbom/*.cdx.json). Not a gate: the builder of the two gates below
# (sbom is their prerequisite; it has no CI job of its own).
sbom:
    @uv run --frozen python tools/gates/sbom.py

# Gate: the known vulnerabilities in the dependencies - OSV-Scanner over the SBOM with the
# SpecMgrDemo baseline level gate (a Critical or High finding stops in each case, a finding
# that is not in the baseline stops, a baseline line without a finding is a warning). The
# gate fails closed and exits 1 in every failure mode - the deviation of the house
# 0/1/2 contract, pinned by REQ-002, documented in the script docstring. Opt-in per D20:
# the gate needs the network (api.osv.dev and the checksummed download of the scanner).
vuln-scan: sbom
    @{{ just_executable() }} _gate vuln_scan.py 120.110

# Gate: the licences of the SBOM against tools/license/permitted-licenses.txt (the table
# of names tools/license/license-names.txt gives the identity of the free names); the
# NOTICE and license-attribution check folds in (the SpecMgr model: the NOTICE lists the
# direct runtime dependencies, for the AGPL-family repositories). Opt-in per D20.
license-check: sbom
    @{{ just_executable() }} _gate license_check.py 120.120

# Gate: the dead code of the repository, per language pack (python: vulture, dotnet:
# roe, java: PMD, js-ts: knip, lua: luacheck; SQL is reported as deferred - no viable
# tooling). Blocking by default: exit 1 on any finding, no WARN mode; a finding is
# removed only through explicit per-pack configuration (the whitelist/suppression
# surfaces of the packs, packs/*/README.md). The tools are pinned in tools/versions.env;
# every install path follows the standard's pinning rules.
dead-code:
    @{{ just_executable() }} _gate dead_code.py 130.100

# Gate expansion (feat-6-gate-improvement-1-2-0, phase 140; the Tier 1 gates the owner
# confirmed on 2026-12-28: diagrams, check-branch-flow, the per-pack build/format/test
# gates; decision D25).

# Gate: the committed diagram SVGs are complete and up to date: it renders
# diagrams/**/*.puml offline in the digest-pinned PlantUML container (PLANTUML_IMAGE of
# tools/versions.env) and fails on a stale or an orphaned SVG. A repository without
# diagrams passes. The builder is render-diagrams below, not this gate (the GraphMgr and
# SpecVwr precedent).
diagrams:
    @{{ just_executable() }} _gate diagrams.py 140.100

# Render the diagram SVGs again and remove the orphaned SVGs (not a gate: the builder of
# the diagrams gate above; it has no CI job of its own).
render-diagrams:
    @uv run --frozen python tools/gates/diagrams.py --render

# Gate: a pull request into main comes from a release/* branch of this repository (the
# GraphMgr precedent). It fails closed (exit 2) without the event context or
# GITHUB_TOKEN; other events and a local run pass. The CI job is branch-flow.yml
# (pull_request_target); `--base REF --head REF` simulates a pull request locally.
check-branch-flow *args:
    @{{ just_executable() }} _gate check_branch_flow.py 140.110 {{ args }}

# The per-pack build, format and test gates (feat-6, task 140.120; REQ-007): the dotnet,
# java and js-ts packs carry their build, format and test gates (the GraphMgr dotnet trio
# as the model); python stays on lint-python and test-gates. Each gate detects the
# projects of its pack at the root of the repository; a repository without a project of
# the pack passes the gate with an informational line (the dead-code "no language"
# pattern) - this repository is python-only, all nine pass here vacuously.

# Gate: the C# code follows .editorconfig (dotnet format --verify-no-changes after a
# locked restore; the GraphMgr model).
format-dotnet:
    @{{ just_executable() }} _gate format_dotnet.py 140.120

# Gate: the dotnet projects build in Release with 0 warnings (locked restore,
# /warnaserror; the GraphMgr model).
build-dotnet:
    @{{ just_executable() }} _gate build_dotnet.py 140.120

# Gate: the unit tests of the dotnet projects pass (dotnet test -c Release after a
# locked restore).
test-dotnet:
    @{{ just_executable() }} _gate test_dotnet.py 140.120

# Gate: the Java code follows the formatter the pom wires in (the Maven Wrapper runs
# spotless:check; the java pack toolchain).
format-java:
    @{{ just_executable() }} _gate format_java.py 140.120

# Gate: the java project builds with the Maven Wrapper (package, compiler warnings as
# errors; the java pack toolchain).
build-java:
    @{{ just_executable() }} _gate build_java.py 140.120

# Gate: the unit tests of the java project pass (./mvnw test; the java pack toolchain).
test-java:
    @{{ just_executable() }} _gate test_java.py 140.120

# Gate: the js-ts code follows the format check of the project (pnpm run format:check
# after the frozen install; the js-ts pack toolchain).
format-js-ts:
    @{{ just_executable() }} _gate format_js_ts.py 140.120

# Gate: the js-ts project builds (pnpm run build after the frozen install).
build-js-ts:
    @{{ just_executable() }} _gate build_js_ts.py 140.120

# Gate: the unit tests of the js-ts project pass (pnpm exec vitest run after the frozen
# install).
test-js-ts:
    @{{ just_executable() }} _gate test_js_ts.py 140.120

# Optional Tier 2 adoption (feat-6-gate-improvement-1-2-0, phase 150; the owner-confirmed
# optional gates, adopted per consuming repository; decision D26). The mandatory nine
# gates are unchanged; these items ship as recipes, gates and rules - present and
# documented per pack (packs/*/README.md). The property-test and mutation recipes have
# NO CI job of their own: the plan pins their cadence (nightly or manual, not a
# per-PR gate) and the adoption is per consuming repository.

# Gate: the coverage report of the python pack, REPORT-FIRST (the pytest suite under
# coverage.py, the report in build/coverage/; no threshold at adoption - a consuming
# repository sets `python <percent>` in tools/coverage/thresholds.txt from its measured
# baseline; the SpecMgrDemo report-first model).
coverage-python:
    @{{ just_executable() }} _gate coverage_python.py 150.100

# Gate: the coverage report of the java pack with JaCoCo, report-first (the unit tests
# under the JaCoCo goals of the Maven Wrapper, the report in target/site/jacoco/; the
# threshold line `java <percent>` in tools/coverage/thresholds.txt).
coverage-java:
    @{{ just_executable() }} _gate coverage_java.py 150.100

# Gate: the coverage report of the js-ts pack with the Vitest v8 provider, report-first
# (the unit tests under `vitest run --coverage`, the report in coverage/; the threshold
# line `js-ts <percent>` in tools/coverage/thresholds.txt).
coverage-js-ts:
    @{{ just_executable() }} _gate coverage_js_ts.py 150.100

# Gate: the coverage report of the dotnet pack with coverlet, report-first (the unit
# tests with the XPlat Code Coverage collector, the report in TestResults/; the
# threshold line `dotnet <percent>` in tools/coverage/thresholds.txt).
coverage-dotnet:
    @{{ just_executable() }} _gate coverage_dotnet.py 150.100

# Gate: the breaking changes of the OpenAPI contract with oasdiff (the SpecMgrDemo
# model: the contract against the merge base of the target branch - a pull request to
# dev compares with dev, a release pull request to main with main; the base comes from
# $GITHUB_BASE_REF in CI, else origin/dev). The gate runs ONLY where the repository
# carries a contract (default contracts/openapi.yaml): a repository without one passes
# vacuously - this repository carries none. A breaking change needs an ignore-file
# entry and a higher contract version. `--base REF --contract PATH --ignore PATH
# --severity-levels PATH` override the defaults.
breaking-changes *args:
    @{{ just_executable() }} _gate breaking_changes.py 150.120 {{ args }}

# Recipe: the property tests of the java project with jqwik (opt-in; the PropertyTest
# classes of the pom under the Maven Wrapper; nightly or manual cadence, not a per-PR
# gate - no CI job; the SpecMgrDemo model).
property-test-java:
    @{{ just_executable() }} _gate property_test_java.py 150.110

# Recipe: the property tests of the js-ts project with fast-check (opt-in; the
# `test:property` script after the frozen install; nightly or manual cadence, not a
# per-PR gate - no CI job; the SpecMgrDemo model).
property-test-js-ts:
    @{{ just_executable() }} _gate property_test_js_ts.py 150.110

# Recipe: the mutation tests of the java project with PIT (opt-in; the mutationCoverage
# goal of the Maven Wrapper, the report in target/pit-reports/; nightly or manual
# cadence, NOT a per-PR gate - no CI job; the SpecMgrDemo model).
mutation-java:
    @{{ just_executable() }} _gate mutation_java.py 150.130

# Recipe: the mutation tests of the js-ts project with Stryker (opt-in; the
# `stryker run` after the frozen install, the report as stryker.config.json configures
# it; nightly or manual cadence, NOT a per-PR gate - no CI job; the SpecMgrDemo model).
mutation-js-ts:
    @{{ just_executable() }} _gate mutation_js_ts.py 150.130

# Diagnostic: the installed tool versions against tools/versions.env (a mismatch exits 1).
verify-tools:
    @{{ just_executable() }} _gate verify_tools.py 120.110

# Gate: the generated READMEs byte-match their README TXT variants (feat-4, REQ-004).
check-readme:
    @{{ just_executable() }} _gate check_readme.py 120.130

# Lint: the Python files pass ruff (format and check).
lint-python:
    @uv run --frozen ruff format --check .
    @uv run --frozen ruff check .

# Test: each own gate passes on good and fails on bad examples (tests/).
test-gates:
    @uv run --frozen pytest

# Make tools/standard-manifest.json from tools/standard-files.txt (not a gate).
make-manifest *args:
    @uv run --frozen python tools/release/make-manifest.py {{ args }}

# Build: README.md, README.de.md and README.fr.md from the README TXT variants (not a gate).
make-readme:
    @uv run --frozen python tools/gates/make_readme.py

# Release, step 1 of 2: on a release/* branch - regenerate the manifest, pin it and commit the release (owner-run, not a gate).
release-prepare version:
    #!/usr/bin/env bash
    set -euo pipefail
    branch=$(git symbolic-ref --quiet --short HEAD || true)
    case "$branch" in
        release/*) ;;
        *) echo "release-prepare: run on a release/* branch, not '${branch:-a detached HEAD}'" >&2; exit 1 ;;
    esac
    if [ -n "$(git status --porcelain)" ]; then
        echo "release-prepare: the working tree is not clean" >&2; exit 1
    fi
    if git rev-parse --quiet --verify "refs/tags/v{{version}}" >/dev/null || [ -n "$(git ls-remote --tags origin "refs/tags/v{{version}}")" ]; then
        echo "release-prepare: the tag v{{version}} already exists" >&2; exit 1
    fi
    if [ "$(sed -n 's/^STANDARD_VERSION=//p' tools/standard.env)" = "{{version}}" ]; then
        echo "release-prepare: tools/standard.env already records {{version}} - the release is prepared" >&2; exit 1
    fi
    uv run --frozen python tools/release/make-manifest.py --version "{{version}}" --write
    pin=$(uv run --frozen python -c "import hashlib; print(hashlib.sha256(open('tools/standard-manifest.json', 'rb').read()).hexdigest())")
    sed -i "s/^STANDARD_VERSION=.*/STANDARD_VERSION={{version}}/" tools/standard.env
    sed -i "s/^STANDARD_MANIFEST_SHA256=.*/STANDARD_MANIFEST_SHA256=${pin}/" tools/standard.env
    just check-standard
    git add tools/standard-manifest.json tools/standard.env
    git commit -m "chore(release): v{{version}}"
    echo "release-prepare: v{{version}} committed on ${branch}; push it, merge the pull request into main, then run 'just release-publish {{version}}' on main"

# Release, step 2 of 2: on main after the release merge - tag, push the tag and create the GitHub release (owner-run, not a gate).
release-publish version:
    #!/usr/bin/env bash
    set -euo pipefail
    branch=$(git symbolic-ref --quiet --short HEAD || true)
    if [ "$branch" != "main" ]; then
        echo "release-publish: run on main, not '${branch:-a detached HEAD}' - tags come only from main" >&2; exit 1
    fi
    if [ -n "$(git status --porcelain)" ]; then
        echo "release-publish: the working tree is not clean" >&2; exit 1
    fi
    git fetch --quiet origin main
    if [ "$(git rev-parse HEAD)" != "$(git rev-parse origin/main)" ]; then
        echo "release-publish: main is not at origin/main - pull or push first" >&2; exit 1
    fi
    recorded=$(sed -n 's/^STANDARD_VERSION=//p' tools/standard.env)
    if [ "$recorded" != "{{version}}" ]; then
        echo "release-publish: tools/standard.env records STANDARD_VERSION=${recorded}, not {{version}} - run 'just release-prepare {{version}}' on the release branch first" >&2; exit 1
    fi
    if git rev-parse --quiet --verify "refs/tags/v{{version}}" >/dev/null || [ -n "$(git ls-remote --tags origin "refs/tags/v{{version}}")" ]; then
        echo "release-publish: the tag v{{version}} already exists" >&2; exit 1
    fi
    just check-standard
    git tag "v{{version}}"
    git push origin "v{{version}}"
    gh release create "v{{version}}" tools/standard-manifest.json --verify-tag --title "v{{version}}" --notes "biz.dfch.CiGateCi v{{version}}: the marker manifest for this standard version."
