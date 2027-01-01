# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""verify-tools logic on fixed probe outputs (feat-4-v1-1-0-betterleaks-gate-documentation,
REQ-007, task 120.150; feat-6-gate-improvement-1-2-0, task 160.110): the version parse of
the probe formats verified against the pinned tools, the match/mismatch/skip
classification of a tool probe, the image comparison - without Docker, with a malformed
pin, and on every digest branch (a matching digest, no RepoDigests, a differing digest,
pulled by digest only, not pulled) - and the operational failure of an unreadable
versions.env. The real machine is environment-dependent, so the recipe proves itself in
its CI job, not in this suite; the main() tests stub the probes and use a fixture
versions.env."""

import subprocess
from pathlib import Path

import pytest

from _lib import EXIT_ERROR, EXIT_FAIL, EXIT_PASS, GateError

import verify_tools

# A well-formed image pin of the form check-pins enforces.
PIN = "example/image:1.0@sha256:" + "0" * 64


def write_versions(root: Path) -> None:
    """Write a complete fixture tools/versions.env (every probed key present)."""
    (root / "tools").mkdir(parents=True, exist_ok=True)
    (root / "tools" / "versions.env").write_text(
        "UV_VERSION=1.0.0\n"
        "JUST_VERSION=2.0.0\n"
        "PRE_COMMIT_VERSION=3.0.0\n"
        "SPECMGR_VERSION=4.0.0\n"
        "REUSE_VERSION=5.0.0\n"
        "ZIZMOR_VERSION=6.0.0\n"
        f"ACTIONLINT_IMAGE={PIN}\n"
        "BETTERLEAKS_IMAGE=example/betterleaks:2.0@sha256:" + "1" * 64 + "\n",
        encoding="utf-8",
    )


def test_first_version_parses_the_verified_probe_formats():
    # The output formats verified against the pinned tools before the recipe was wired.
    assert verify_tools.first_version("uv 0.13.17 (x86_64-unknown-linux-gnu)\n") == "0.13.17"
    assert verify_tools.first_version("just 1.60.0\n") == "1.60.0"
    assert verify_tools.first_version("pre-commit 4.7.0\n") == "4.7.0"
    assert verify_tools.first_version("reuse, version 6.3.0\n\nThis program is free software...\n") == "6.3.0"
    assert verify_tools.first_version("zizmor 1.33.1\n") == "1.33.1"
    assert verify_tools.first_version("0.40.0\n") == "0.40.0"
    assert verify_tools.first_version("no version here\n") is None


def test_check_tool_match():
    status, detail = verify_tools.check_tool("X_VERSION", "1.2.3", ["echo", "tool 1.2.3"])
    assert (status, detail) == (verify_tools.MATCH, "1.2.3 == 1.2.3")


def test_check_tool_mismatch():
    status, detail = verify_tools.check_tool("X_VERSION", "9.9.9", ["echo", "tool 1.2.3"])
    assert status == verify_tools.MISMATCH
    assert "found 1.2.3" in detail


def test_check_tool_missing_binary_skips():
    status, detail = verify_tools.check_tool("X_VERSION", "1.2.3", ["definitely-not-a-tool-xyz", "--version"])
    assert status == verify_tools.SKIPPED
    assert "not installed" in detail


def test_check_tool_unsupported_probe_skips():
    status, detail = verify_tools.check_tool("X_VERSION", "1.2.3", ["false"])
    assert status == verify_tools.SKIPPED
    assert "the probe failed" in detail


def test_check_tool_unparseable_output_skips():
    status, detail = verify_tools.check_tool("X_VERSION", "1.2.3", ["echo", "no version here"])
    assert status == verify_tools.SKIPPED
    assert "cannot parse" in detail


def test_check_image_without_docker_skips():
    status, detail = verify_tools.check_image("X_IMAGE", PIN, None)
    assert status == verify_tools.SKIPPED
    assert "Docker" in detail


def test_check_image_malformed_pin_skips():
    status, detail = verify_tools.check_image("X_IMAGE", "example/image:1.0", ["docker"])
    assert status == verify_tools.SKIPPED
    assert "sha256" in detail


# The digest branches of check_image (feat-6-gate-improvement-1-2-0, task 160.110; the
# review gap: the no-Docker and malformed-pin skips are covered above, the digest branches
# were not). A stub docker CLI stands in: the tag reference resolves when tag_exists, the
# RepoDigests probe prints repo_digests, and the full pin resolves when pin_exists.
REFERENCE = "example/image:1.0"  # the <name>:<tag> reference of PIN


class FakeDocker:
    """A stub `docker image inspect`: see the branch-test comment above."""

    def __init__(self, tag_exists: bool, repo_digests: str, pin_exists: bool):
        self.tag_exists = tag_exists
        self.repo_digests = repo_digests
        self.pin_exists = pin_exists

    def __call__(self, command: list[str], **kwargs: object) -> subprocess.CompletedProcess[str]:
        if "--format" in command:
            return subprocess.CompletedProcess(command, 0, stdout=self.repo_digests, stderr="")
        resolved = self.tag_exists if command[-1] == REFERENCE else self.pin_exists
        return subprocess.CompletedProcess(command, 0 if resolved else 1, stdout="", stderr="")


def stub_docker(monkeypatch, fake: FakeDocker) -> None:
    monkeypatch.setattr(subprocess, "run", fake)


def test_check_image_tag_with_matching_digest_matches(monkeypatch):
    # Branch (a): the tag reference resolves and its RepoDigests carry the pinned digest.
    stub_docker(
        monkeypatch, FakeDocker(tag_exists=True, repo_digests=f"{REFERENCE}@sha256:{'0' * 64}\n", pin_exists=False)
    )
    status, detail = verify_tools.check_image("X_IMAGE", PIN, ["docker"])
    assert status == verify_tools.MATCH
    assert "has the pinned digest" in detail


def test_check_image_without_repo_digests_mismatches(monkeypatch):
    # Branch (b): the tag resolves but the local image has no RepoDigests at all.
    stub_docker(monkeypatch, FakeDocker(tag_exists=True, repo_digests="[]\n", pin_exists=False))
    status, detail = verify_tools.check_image("X_IMAGE", PIN, ["docker"])
    assert status == verify_tools.MISMATCH
    assert "has no digest" in detail


def test_check_image_with_differing_digest_mismatches(monkeypatch):
    # Branch (c): the tag resolves, but the local digest differs from the pinned one.
    stub_docker(
        monkeypatch, FakeDocker(tag_exists=True, repo_digests=f"{REFERENCE}@sha256:{'1' * 64}\n", pin_exists=False)
    )
    status, detail = verify_tools.check_image("X_IMAGE", PIN, ["docker"])
    assert status == verify_tools.MISMATCH
    # The report names the local digest (the sha256:... token of the RepoDigests line).
    assert "is sha256:" + "1" * 64 in detail
    assert "but the pin is" in detail


def test_check_image_pulled_by_digest_only_matches(monkeypatch):
    # The pin itself (the full <name>:<tag>@sha256:... reference) resolves: pulled by digest.
    stub_docker(monkeypatch, FakeDocker(tag_exists=False, repo_digests="[]", pin_exists=True))
    status, detail = verify_tools.check_image("X_IMAGE", PIN, ["docker"])
    assert status == verify_tools.MATCH
    assert "pulled by digest" in detail


def test_check_image_not_pulled_skips(monkeypatch):
    # Neither the tag reference nor the full pin resolves: the image is not pulled.
    stub_docker(monkeypatch, FakeDocker(tag_exists=False, repo_digests="[]", pin_exists=False))
    status, detail = verify_tools.check_image("X_IMAGE", PIN, ["docker"])
    assert status == verify_tools.SKIPPED
    assert "not pulled locally" in detail


def test_main_without_versions_env_is_an_error(tmp_path):
    with pytest.raises(GateError):
        verify_tools.main(["--root", str(tmp_path)])


def test_main_bad_usage_is_an_error():
    assert verify_tools.main(["--bogus"]) == EXIT_ERROR


def test_main_one_line_per_key_and_mismatch_exits_fail(tmp_path, monkeypatch, capsys):
    write_versions(tmp_path)
    asked: list[str] = []

    def fake_tool(key, pin, command):
        asked.append(key)
        if key == "JUST_VERSION":
            return verify_tools.MISMATCH, f"found 0.0.1, but {key} pins {pin}"
        return verify_tools.MATCH, f"{pin} == {pin}"

    monkeypatch.setattr(verify_tools, "check_tool", fake_tool)
    monkeypatch.setattr(verify_tools, "docker_ready", lambda: None)
    assert verify_tools.main(["--root", str(tmp_path)]) == EXIT_FAIL
    out = capsys.readouterr().out
    assert asked == [
        "UV_VERSION",
        "JUST_VERSION",
        "PRE_COMMIT_VERSION",
        "SPECMGR_VERSION",
        "REUSE_VERSION",
        "ZIZMOR_VERSION",
    ]
    assert out.count("MISMATCH") == 1
    assert out.count("SKIPPED") == 2  # the two image keys: Docker is not available
    assert "5 match, 1 mismatch, 2 skipped" in out


def test_main_all_match_exits_pass(tmp_path, monkeypatch):
    write_versions(tmp_path)
    monkeypatch.setattr(verify_tools, "check_tool", lambda key, pin, command: (verify_tools.MATCH, f"{pin} == {pin}"))
    monkeypatch.setattr(verify_tools, "check_image", lambda key, pin, docker: (verify_tools.MATCH, f"{pin} is present"))
    monkeypatch.setattr(verify_tools, "docker_ready", lambda: ["docker"])
    assert verify_tools.main(["--root", str(tmp_path)]) == EXIT_PASS
