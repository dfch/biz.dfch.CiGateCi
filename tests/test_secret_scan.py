# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""secret-scan on a scratch repo: it passes on a clean history and fails, redacted, on a
seeded secret (feat-4-v1-1-0-betterleaks-gate-documentation, REQ-001, ACC-001).

The seeded fixture is never a file of this repository: the repo's own secret-scan scans
the history and reuse-lint lists untracked files, so the test builds a scratch repo at
runtime under the test tmp dir (outside the working tree) and removes it afterwards.
The gate runs a container, so these tests skip when Docker is unavailable and the
offline suite stays intact."""

import shutil
import subprocess
from pathlib import Path

import pytest

from _lib import EXIT_FAIL, EXIT_PASS, GateError

import secret_scan

# The example secret of the AWS documentation: obviously fake, but shaped like the rule
# fires on (verified against the pinned betterleaks v2.0.3 container: rule generic-api-key).
# The value is assembled from fragments on purpose: the repo's own secret-scan scans the
# history of every commit, and the full 40-character literal in this file was a finding of
# it (betterleaks v2.0.3, rule generic-api-key, LOW confidence; found at the feat-4 phase
# 120 boundary, in the phase 110 commit). The fragments keep the literal out of the source;
# the scratch repo the test builds still receives the full value at runtime, so the test
# verifies exactly the same behaviour.
SECRET = "wJalrXUtnFEMI" + "/K7MDENG" + "/bPxRfiCYEXAMPLEKEY"


def docker_available() -> bool:
    """True when Docker is installed and the daemon answers (the gate runs a container)."""
    if shutil.which("docker") is None:
        return False
    probe = subprocess.run(["docker", "info"], capture_output=True)
    return probe.returncode == 0


requires_docker = pytest.mark.skipif(
    not docker_available(), reason="Docker is not available (the gate runs a container)"
)


def git(repo: Path, *args: str) -> None:
    """Run one git command in the scratch repo and stop on its failure."""
    subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True)


def build_repo(root: Path, *, seeded: bool) -> Path:
    """Build a scratch git repo with one commit; seeded adds a commit with a synthetic secret."""
    root.mkdir(parents=True)
    git(root, "init", "-q", "-b", "main", ".")
    git(root, "config", "user.email", "test@example.com")
    git(root, "config", "user.name", "Test")
    (root / "README.md").write_text("# scratch repo\n", encoding="utf-8")
    git(root, "add", "README.md")
    git(root, "commit", "-qm", "init")
    if seeded:
        (root / "creds.txt").write_text(f"aws_secret_access_key = {SECRET}\n", encoding="utf-8")
        git(root, "add", "creds.txt")
        git(root, "commit", "-qm", "add a synthetic secret")
    return root


@requires_docker
def test_clean_repo_passes(tmp_path):
    repo = build_repo(tmp_path / "clean", seeded=False)
    try:
        assert secret_scan.main(["--root", str(repo)]) == EXIT_PASS
    finally:
        shutil.rmtree(repo, ignore_errors=True)


@requires_docker
def test_seeded_repo_fails_with_redacted_finding(tmp_path, capfd):
    repo = build_repo(tmp_path / "seeded", seeded=True)
    try:
        assert secret_scan.main(["--root", str(repo)]) == EXIT_FAIL
        captured = capfd.readouterr()
        output = captured.out + captured.err
        assert "REDACTED" in output
        assert SECRET not in output
    finally:
        shutil.rmtree(repo, ignore_errors=True)


def test_bad_root_is_an_error(tmp_path):
    with pytest.raises(GateError):
        secret_scan.main(["--root", str(tmp_path / "missing")])
