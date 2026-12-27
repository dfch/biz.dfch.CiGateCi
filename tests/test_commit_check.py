# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""commit-check on a fixture git repository: a conventional subject passes, a free-form one
fails (feat-1, task 110.140)."""

import subprocess

from _lib import EXIT_ERROR, EXIT_FAIL, EXIT_PASS

import commit_check

HOOK = r"""minimum_pre_commit_version: "4.7.0"
repos:
  - repo: local
    hooks:
      - id: conventional-commit
        name: Conventional Commits subject
        language: pygrep
        entry: '\A(feat|fix|docs|chore|ci|build|refactor|test|perf|style|revert)(\([^()\s]+\))?!?: \S'
        args: [--multiline, --negate]
        stages: [commit-msg]
"""


def git(*args, cwd):
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True)


def setup_repo(tmp_path, messages):
    git("init", "-q", cwd=tmp_path)
    git("config", "user.email", "t@t", cwd=tmp_path)
    git("config", "user.name", "t", cwd=tmp_path)
    (tmp_path / ".pre-commit-config.yaml").write_text(HOOK, encoding="utf-8")
    (tmp_path / "init.txt").write_text("init", encoding="utf-8")
    git("add", "-A", cwd=tmp_path)
    git("commit", "-qm", "chore: init", cwd=tmp_path)
    for message in messages:
        (tmp_path / "f.txt").write_text(message, encoding="utf-8")
        git("add", "-A", cwd=tmp_path)
        git("commit", "-qm", message, cwd=tmp_path)
    return tmp_path


def check(tmp_path, monkeypatch, messages):
    repo = setup_repo(tmp_path, messages)
    monkeypatch.chdir(repo)
    return commit_check.main(["HEAD~1..HEAD", "--config", str(repo / ".pre-commit-config.yaml")])


def test_conventional_passes(tmp_path, monkeypatch):
    assert check(tmp_path, monkeypatch, ["feat: add thing"]) == EXIT_PASS


def test_nonconventional_fails(tmp_path, monkeypatch):
    assert check(tmp_path, monkeypatch, ["bad message here"]) == EXIT_FAIL


def test_unknown_option_errors(tmp_path, monkeypatch):
    repo = setup_repo(tmp_path, ["feat: x"])
    monkeypatch.chdir(repo)
    assert commit_check.main(["--nope"]) == EXIT_ERROR
