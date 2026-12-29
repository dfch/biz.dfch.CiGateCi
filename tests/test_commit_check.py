# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""commit-check on a fixture git repository: a conventional subject passes, a free-form
one fails (feat-1, task 110.140). The optional SpecVwr rules (feat-6, task 150.140;
decision D26): the feature id as the commit scope and the AI Co-authored-by trailer are
disabled without the config file tools/commit/specvwr-rules.yaml, and a repository
with the config fails a commit that breaks a rule it enables."""

import subprocess

import pytest

from _lib import EXIT_ERROR, EXIT_FAIL, EXIT_PASS, GateError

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


def setup_repo(tmp_path, messages, specvwr=None):
    git("init", "-q", cwd=tmp_path)
    git("config", "user.email", "t@t", cwd=tmp_path)
    git("config", "user.name", "t", cwd=tmp_path)
    (tmp_path / ".pre-commit-config.yaml").write_text(HOOK, encoding="utf-8")
    if specvwr is not None:
        (tmp_path / "tools" / "commit").mkdir(parents=True)
        (tmp_path / "tools" / "commit" / "specvwr-rules.yaml").write_text(specvwr, encoding="utf-8")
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


def check_specvwr(tmp_path, monkeypatch, messages, specvwr):
    repo = setup_repo(tmp_path, messages, specvwr=specvwr)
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


# --- the optional SpecVwr rules (feat-6, task 150.140; decision D26) ----------------------


def test_specvwr_rules_disabled_by_default(tmp_path, monkeypatch):
    # Without the config file: a non-feature scope and an AI trailer pass (the
    # conventional-commit rule only).
    first = tmp_path / "a"
    first.mkdir()
    assert check(first, monkeypatch, ["docs(tsk): add the task list"]) == EXIT_PASS
    second = tmp_path / "b"
    second.mkdir()
    message = "docs(feat-6): add the gate\n\nCo-authored-by: Claude <noreply@example.invalid>\n"
    assert check(second, monkeypatch, [message]) == EXIT_PASS


def test_feature_id_scope_passes(tmp_path, monkeypatch):
    specvwr = "feature_id: feat-42\n"
    assert check_specvwr(tmp_path, monkeypatch, ["docs(feat-42): add the gate"], specvwr) == EXIT_PASS


def test_feature_id_scope_fails_on_another_scope(tmp_path, monkeypatch):
    specvwr = "feature_id: feat-42\n"
    assert check_specvwr(tmp_path, monkeypatch, ["docs(other): add the gate"], specvwr) == EXIT_FAIL


def test_feature_id_scope_fails_without_a_scope(tmp_path, monkeypatch):
    specvwr = "feature_id: feat-42\n"
    assert check_specvwr(tmp_path, monkeypatch, ["docs: add the gate"], specvwr) == EXIT_FAIL


def test_feature_id_scope_breaking_marker_passes(tmp_path, monkeypatch):
    specvwr = "feature_id: feat-42\n"
    assert check_specvwr(tmp_path, monkeypatch, ["feat(feat-42)!: drop the old gate"], specvwr) == EXIT_PASS


def test_ai_trailer_fails(tmp_path, monkeypatch):
    specvwr = "ai_assistant_names:\n  - claude\n  - anthropic\n"
    message = "docs(feat-6): add the gate\n\nCo-authored-by: Claude <noreply@example.invalid>\n"
    assert check_specvwr(tmp_path, monkeypatch, [message], specvwr) == EXIT_FAIL


def test_ai_trailer_is_case_insensitive(tmp_path, monkeypatch):
    specvwr = "ai_assistant_names:\n  - claude\n"
    message = "docs(feat-6): add the gate\n\nCO-AUTHORED-BY: Claude <noreply@example.invalid>\n"
    assert check_specvwr(tmp_path, monkeypatch, [message], specvwr) == EXIT_FAIL


def test_human_co_author_passes(tmp_path, monkeypatch):
    specvwr = "ai_assistant_names:\n  - claude\n  - anthropic\n"
    message = "docs(feat-6): add the gate\n\nCo-authored-by: Jane Doe <jane@example.invalid>\n"
    assert check_specvwr(tmp_path, monkeypatch, [message], specvwr) == EXIT_PASS


def test_mention_of_an_ai_in_the_body_passes(tmp_path, monkeypatch):
    # Only trailer lines are blocked (the SpecVwr semantics); a mention is not a trailer.
    specvwr = "ai_assistant_names:\n  - claude\n"
    message = "docs(feat-6): add the gate\n\nThe rules are in AGENTS.md and CLAUDE.md.\n"
    assert check_specvwr(tmp_path, monkeypatch, [message], specvwr) == EXIT_PASS


def test_both_rules_together(tmp_path, monkeypatch):
    specvwr = "feature_id: feat-42\nai_assistant_names:\n  - claude\n"
    assert (
        check_specvwr(
            tmp_path,
            monkeypatch,
            ["docs(feat-42): add the gate\n\nCo-authored-by: Claude <noreply@example.invalid>\n"],
            specvwr,
        )
        == EXIT_FAIL
    )


def test_unknown_key_is_an_error(tmp_path, monkeypatch):
    repo = setup_repo(tmp_path, ["feat: x"], specvwr="feature_idd: feat-42\n")
    monkeypatch.chdir(repo)
    with pytest.raises(GateError, match="unknown key"):
        commit_check.main(["HEAD~1..HEAD", "--config", str(repo / ".pre-commit-config.yaml")])


def test_wrong_feature_id_is_an_error(tmp_path, monkeypatch):
    repo = setup_repo(tmp_path, ["feat: x"], specvwr="feature_id: feat 42\n")
    monkeypatch.chdir(repo)
    with pytest.raises(GateError, match="feature_id"):
        commit_check.main(["HEAD~1..HEAD", "--config", str(repo / ".pre-commit-config.yaml")])


def test_wrong_ai_names_is_an_error(tmp_path, monkeypatch):
    repo = setup_repo(tmp_path, ["feat: x"], specvwr="ai_assistant_names: claude\n")
    monkeypatch.chdir(repo)
    with pytest.raises(GateError, match="ai_assistant_names"):
        commit_check.main(["HEAD~1..HEAD", "--config", str(repo / ".pre-commit-config.yaml")])


def test_empty_ai_names_list_is_an_error(tmp_path, monkeypatch):
    # C4 (decision D31): an empty list is a config error - the rule would be silently
    # disabled although the message demands a non-empty list (the absent key disables it).
    repo = setup_repo(tmp_path, ["feat: x"], specvwr="ai_assistant_names: []\n")
    monkeypatch.chdir(repo)
    with pytest.raises(GateError, match="ai_assistant_names"):
        commit_check.main(["HEAD~1..HEAD", "--config", str(repo / ".pre-commit-config.yaml")])


def test_invalid_utf8_config_is_an_error(tmp_path, monkeypatch):
    # A3 (decision D31): invalid UTF-8 in the config is an unreadable file (GateError,
    # exit 2), never a traceback that escapes main_wrapper (the _lib.load_yaml fix).
    repo = setup_repo(tmp_path, ["feat: x"])
    (repo / "tools" / "commit").mkdir(parents=True)
    (repo / "tools" / "commit" / "specvwr-rules.yaml").write_bytes(b"feature_id: fe\xff\n")
    monkeypatch.chdir(repo)
    with pytest.raises(GateError, match="cannot read the YAML"):
        commit_check.main(["HEAD~1..HEAD", "--config", str(repo / ".pre-commit-config.yaml")])


def test_empty_range_does_not_hide_a_broken_config(tmp_path, monkeypatch):
    # C4 (decision D31): the config is read and checked BEFORE the range early-return -
    # an empty range does not hide an unknown key.
    repo = setup_repo(tmp_path, ["feat: x"], specvwr="feature_idd: feat-42\n")
    monkeypatch.chdir(repo)
    with pytest.raises(GateError, match="unknown key"):
        commit_check.main(["HEAD..HEAD", "--config", str(repo / ".pre-commit-config.yaml")])


def test_empty_range_with_a_valid_config_passes(tmp_path, monkeypatch):
    # The ordering fix keeps the empty-range pass (the config is valid, nothing to check).
    repo = setup_repo(tmp_path, ["feat: x"], specvwr="feature_id: feat-42\n")
    monkeypatch.chdir(repo)
    assert commit_check.main(["HEAD..HEAD", "--config", str(repo / ".pre-commit-config.yaml")]) == EXIT_PASS
