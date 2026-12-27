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

# Gate: no secret in the git history (gitleaks, pinned container).
secret-scan:
    @{{ just_executable() }} _gate secret_scan.py 110.120

# Gate: the repository complies with the REUSE Specification 3.3.
reuse-lint:
    @{{ just_executable() }} _gate reuse_lint.py 110.120

# Gate: the copied standard files match the vendored manifest (the marker, REQ-006).
check-standard:
    @{{ just_executable() }} _gate check_standard.py 110.130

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
