# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""Gate commit-check: the commit messages of a range follow Conventional Commits
(feat-1-ci-gate-standard, REQ-005, REQ-009).

The rule has one source: the pygrep hook `conventional-commit` in .pre-commit-config.yaml.
This script reads its `entry` (the regular expression) and its `args` and applies them as
pre-commit's pygrep does: `--multiline` searches the whole message with re.MULTILINE and
re.DOTALL, and `--negate` fails a message that does not match. Other args stop the gate
(exit 2), so that the hook and the gate cannot drift apart.

The OPTIONAL SpecVwr rules (feat-6-gate-improvement-1-2-0, task 150.140; decision D26):
a consuming repository enables them with the config file
tools/commit/specvwr-rules.yaml, discovered from the working directory; a repository
without the file runs the conventional-commit rule only (the default). The config has
two optional keys, one per rule:

  * feature_id: <the feature id of the repository> - the feature-id-scope rule (the
    SpecVwr rule "the feature id as the commit scope"): every checked subject must be
    `type(<feature_id>)!: subject` (the SpecVwr hook entry with the feature id of the
    repository; a commit without a scope does not pass);
  * ai_assistant_names: [<names>] - the no-ai-co-author rule (the SpecVwr rule "no
    Co-authored-by trailer for AI assistants"): a message fails when a line is a
    Co-authored-by trailer that names one of the names (case-insensitive, as the
    SpecVwr hook; git and GitHub read trailer names without regard to case). Other
    co-authors and other mentions are not blocked.

An unknown key stops the gate (exit 2): the config is checked like the other configs of
the standard. The two rules are applied to every checked commit, after the
conventional-commit rule; a commit that fails any of them is reported with the names of
the rules it fails.

Merge commits are skipped (`git rev-list --no-merges`): GitHub writes their messages
("Merge pull request #N ...") and they do not follow Conventional Commits. The range is
resolved first, so an unknown commit (for example after a force push) fails the gate.

Commits that are already on a protected branch are skipped too: every commit on
`origin/dev`, `origin/main` or `origin/release/*` was checked when its pull request was
merged. The commits that are checked are `git rev-list --no-merges <range> --not
<protected refs>`. A protected ref that does not exist (no `release/*` branch yet) or whose
commit is not in the clone (a shallow clone) is left out; the gate prints the refs it used.
In CI the job checks out with `fetch-depth: 0`, so the refs exist there.

A push event does not trust the pushed branch itself: for a push the exclusion is every
protected ref EXCEPT the ref that is pushed ($GITHUB_REF, else the `ref` of the payload,
mapped to `origin/<branch>`). So a push run on `dev`, `main` or `release/**` checks the
commits that are new relative to the OTHER protected branches. A push that creates a branch
(payload `before` is 40 zeros) checks every new commit, not only the tip: the range is
`<after>` alone.

The range:

* the argument, for example `origin/dev..HEAD` or `<base>..<head>`;
* without an argument in GitHub Actions: from the event payload ($GITHUB_EVENT_PATH):
  `pull_request` (and `pull_request_target`) -> `<base sha>..<head sha>`; `push` ->
  `<before>..<after>`, or `<after>` (every commit not on another protected branch) for a
  new branch. So the workflow step is only `just commit-check`, with no expression and no
  shell in the workflow. An event whose payload is missing or unreadable stops the gate
  (exit 2; fail closed), and so does a base or head commit that is not in the clone;
* else `origin/dev..HEAD`.

A range with no commit left to check passes, with a message. The SpecVwr config is read
and checked before the range (decision D31, review fix C4): an empty range hides neither a
broken config nor an unknown key, and an empty `ai_assistant_names` list is a config error
(the rule would be silently disabled although the message demands a non-empty list).

Usage: uv run --frozen python tools/gates/commit_check.py [range] [--config FILE]
"""

import json
import os
import re
import subprocess
from pathlib import Path
from typing import Any, NamedTuple

from _lib import EXIT_ERROR, EXIT_FAIL, EXIT_PASS, REPO_ROOT, GateError, load_yaml, main_wrapper

HOOK_ID = "conventional-commit"
DEFAULT_RANGE = "origin/dev..HEAD"
NULL_SHA = "0" * 40
# The protected branches, as remote-tracking refs (git for-each-ref patterns: a pattern
# matches the ref itself or every ref below it up to a slash).
PROTECTED_PATTERNS = ["refs/remotes/origin/dev", "refs/remotes/origin/main", "refs/remotes/origin/release/"]
# The events of a pull request; ci.yml uses pull_request.
PULL_REQUEST_EVENTS = ("pull_request", "pull_request_target")
BRANCH_PREFIX = "refs/heads/"
REMOTE_PREFIX = "refs/remotes/origin/"
# The pygrep args that this script implements.
SUPPORTED_ARGS = {"--multiline", "--negate", "--ignore-case"}

# The optional SpecVwr rules (feat-6, task 150.140; decision D26): the config file of a
# repository, discovered from the working directory; without the file the rules are
# disabled (the default). The keys, one per rule: feature_id (the feature-id-scope
# rule) and ai_assistant_names (the no-ai-co-author rule).
SPECVWR_CONFIG = Path("tools") / "commit" / "specvwr-rules.yaml"
# The Conventional Commit types of the SpecVwr hook (the same list the conventional
# commit hook of the standard uses).
COMMIT_TYPES = "feat|fix|docs|chore|ci|build|refactor|test|perf|style|revert"
FEATURE_ID_SHAPE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")
AI_NAME_SHAPE = re.compile(r"[A-Za-z][A-Za-z0-9_-]*")


class HookRule:
    """The rule of a pygrep commit-msg hook: a pattern and whether a match passes or fails."""

    def __init__(self, entry: str, args: list[str]) -> None:
        unknown = set(args) - SUPPORTED_ARGS
        if unknown:
            raise GateError(f"the hook {HOOK_ID} has pygrep args that commit_check.py does not implement: {unknown}")
        if "--multiline" not in args:
            raise GateError(f"the hook {HOOK_ID} must use --multiline (it checks the subject with \\A)")
        flags = re.MULTILINE | re.DOTALL
        if "--ignore-case" in args:
            flags |= re.IGNORECASE
        self.pattern = re.compile(entry, flags)
        self.negate = "--negate" in args

    def passes(self, message: str) -> bool:
        """Return True if pre-commit's pygrep hook would pass the message."""
        found = self.pattern.search(message) is not None
        return found if self.negate else not found


class SpecVwrRules:
    """The optional SpecVwr rules of a repository (tools/commit/specvwr-rules.yaml).

    A rule is enabled by its key in the config: feature_id enables the feature-id-scope
    rule (the subject must be `type(<feature_id>)!: subject`, the SpecVwr hook entry
    with the feature id of the repository), ai_assistant_names enables the
    no-ai-co-author rule (a Co-authored-by trailer that names an AI assistant fails the
    message). Without the config file no rule is enabled.
    """

    def __init__(self, path: Path) -> None:
        self.path = path
        self.feature_id: str | None = None
        self.scope_pattern: re.Pattern[str] | None = None
        self.trailer_pattern: re.Pattern[str] | None = None
        data = load_yaml(path)
        if data is None:
            data = {}
        if not isinstance(data, dict):
            raise GateError(f"{path}: the config is not a YAML mapping")
        unknown = set(data) - {"feature_id", "ai_assistant_names"}
        if unknown:
            raise GateError(
                f"{path}: unknown key(s) {sorted(unknown)}; the config has the keys feature_id and ai_assistant_names"
            )
        feature_id = data.get("feature_id")
        if feature_id is not None:
            if not isinstance(feature_id, str) or not FEATURE_ID_SHAPE.fullmatch(feature_id):
                raise GateError(
                    f"{path}: feature_id is {feature_id!r}; it is the feature id of the repository as a plain token "
                    "(for example feat-6)"
                )
            self.feature_id = feature_id
            # The SpecVwr hook entry, with the feature id of the repository (the hook
            # uses --multiline; \A anchors the subject, and the pattern does not cross
            # a line, so re.MULTILINE carries the same semantics).
            self.scope_pattern = re.compile(rf"\A({COMMIT_TYPES})\({re.escape(feature_id)}\)!?: \S", re.MULTILINE)
        names = data.get("ai_assistant_names")
        if names is not None:
            # Decision D31 (review fix C4): an empty list is a config error - the rule
            # would be silently disabled although the message demands a non-empty list.
            # The absent key (None) disables the rule; `[]` does not.
            if (
                not isinstance(names, list)
                or not names
                or not all(isinstance(name, str) and AI_NAME_SHAPE.fullmatch(name) for name in names)
            ):
                raise GateError(
                    f"{path}: ai_assistant_names is {names!r}; it is a non-empty list of plain names (for example "
                    "[claude, anthropic], the set of the SpecVwr hook)"
                )
            # The SpecVwr hook entry (its hook has no --multiline: pre-commit's pygrep
            # searches the message line by line; with re.MULTILINE the `^` matches the
            # start of every line, which is the same check for this pattern).
            alternatives = "|".join(re.escape(name) for name in names)
            self.trailer_pattern = re.compile(
                rf"^\s*co-authored-by:.*\b({alternatives})\b", re.IGNORECASE | re.MULTILINE
            )

    def failures(self, message: str) -> list[str]:
        """The names of the optional rules the message fails (empty: it passes all)."""
        failures: list[str] = []
        if self.scope_pattern is not None and not self.scope_pattern.search(message):
            failures.append(
                f"feature-id-scope (the subject must be `type({self.feature_id})!: subject`; the feature id as "
                "the commit scope - SpecVwr)"
            )
        if self.trailer_pattern is not None and self.trailer_pattern.search(message):
            failures.append(
                "no-ai-co-author (a Co-authored-by trailer names an AI assistant - SpecVwr blocks it; the "
                "names come from tools/commit/specvwr-rules.yaml)"
            )
        return failures


def read_specvwr_rules(cwd: Path) -> SpecVwrRules | None:
    """Read the optional SpecVwr rules of the repository, or None when it has no config file."""
    path = cwd / SPECVWR_CONFIG
    if not path.is_file():
        return None
    return SpecVwrRules(path)


def read_rule(config: Path) -> HookRule:
    """Read the hook `conventional-commit` of .pre-commit-config.yaml."""
    data = load_yaml(config)
    hooks = [
        hook
        for repo in (data or {}).get("repos", [])
        for hook in (repo or {}).get("hooks", [])
        if isinstance(hook, dict) and hook.get("id") == HOOK_ID
    ]
    if len(hooks) != 1:
        raise GateError(f"{config}: expected exactly one hook with the id {HOOK_ID}, found {len(hooks)}")
    hook = hooks[0]
    if hook.get("language") != "pygrep" or "commit-msg" not in (hook.get("stages") or []):
        raise GateError(f"{config}: the hook {HOOK_ID} must be a pygrep hook of the stage commit-msg")
    entry, args = hook.get("entry"), hook.get("args") or []
    if not isinstance(entry, str) or not all(isinstance(arg, str) for arg in args):
        raise GateError(f"{config}: the hook {HOOK_ID} has no text entry or args")
    return HookRule(entry, args)


class EventRange(NamedTuple):
    """The range of a GitHub Actions event, and the remote-tracking ref of a pushed branch."""

    revision_range: str
    # refs/remotes/origin/<branch> for a push event; None for a pull request.
    pushed_ref: str | None = None


def pushed_ref_of(event: dict[str, Any], environ: dict[str, str]) -> str:
    """Return refs/remotes/origin/<branch> of the branch of a push event ($GITHUB_REF, else the payload)."""
    ref = environ.get("GITHUB_REF") or event.get("ref")
    if not isinstance(ref, str) or not ref.startswith(BRANCH_PREFIX) or len(ref) == len(BRANCH_PREFIX):
        raise GateError(f"the push event has no branch ref (GITHUB_REF or `ref`): {ref!r}")
    return REMOTE_PREFIX + ref.removeprefix(BRANCH_PREFIX)


def event_range(environ: dict[str, str]) -> EventRange | None:
    """Return the range of a GitHub Actions event, or None outside GitHub Actions."""
    event_name, event_path = environ.get("GITHUB_EVENT_NAME"), environ.get("GITHUB_EVENT_PATH")
    if not event_name:
        return None
    if not event_path:
        raise GateError(f"the event {event_name} has no payload: GITHUB_EVENT_PATH is not set")
    try:
        event = json.loads(Path(event_path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise GateError(f"cannot read the event payload {event_path}: {error}") from error
    if not isinstance(event, dict):
        raise GateError(f"the event payload {event_path} is not a JSON object")
    if event_name in PULL_REQUEST_EVENTS:
        pull = event.get("pull_request") or {}
        base, head = (pull.get("base") or {}).get("sha"), (pull.get("head") or {}).get("sha")
        if not base or not head:
            raise GateError(f"the {event_name} event has no base.sha or head.sha")
        return EventRange(f"{base}..{head}")
    if event_name == "push":
        before, after = event.get("before"), event.get("after")
        if not after:
            raise GateError("the push event has no `after`")
        # A new branch: GitHub sends 40 zeros as `before`; check every commit of `after` that
        # is not on another protected branch (the exclusion is applied in main).
        revision_range = after if not before or before == NULL_SHA else f"{before}..{after}"
        return EventRange(revision_range, pushed_ref_of(event, environ))
    raise GateError(f"commit-check has no range for the event {event_name}; give the range as an argument")


def git_output(args: list[str], cwd: Path) -> subprocess.CompletedProcess[str]:
    """Run git without check; return the result with text output."""
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)


def protected_refs(cwd: Path) -> list[str]:
    """Return the existing refs of the protected branches whose commit is in the clone, sorted.

    A missing ref is simply not listed; a ref whose commit is missing (a shallow clone) is
    left out with a note, so that `git rev-list --not` cannot fail on it.
    """
    listed = git_output(["for-each-ref", "--format=%(refname)", *PROTECTED_PATTERNS], cwd)
    if listed.returncode != 0:
        raise GateError(f"git for-each-ref failed: {listed.stderr.strip()}")
    result: list[str] = []
    for ref in sorted(listed.stdout.split()):
        if git_output(["rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}"], cwd).returncode == 0:
            result.append(ref)
        else:
            print(f"commit-check: protected ref {ref} left out (its commit is not in the clone)")
    return result


def commits(revision_range: str, cwd: Path, exclude: list[str] | None = None) -> list[str]:
    """Return the non-merge commits of the range that are not reachable from `exclude`, oldest first."""
    command = ["rev-list", "--reverse", "--no-merges", revision_range]
    if exclude:
        command += ["--not", *exclude]
    result = git_output(command, cwd)
    if result.returncode != 0:
        raise GateError(f"git rev-list {revision_range} failed: {result.stderr.strip()}")
    return result.stdout.split()


def message_of(sha: str, cwd: Path) -> str:
    """Return the full message of a commit; a git error stops the gate (exit 2)."""
    try:
        return subprocess.run(
            ["git", "log", "-1", "--format=%B", sha], cwd=cwd, check=True, capture_output=True, text=True
        ).stdout
    except subprocess.CalledProcessError as error:
        raise GateError(f"git log {sha} failed: {error.stderr.strip()}") from error


def main(argv: list[str]) -> int:
    config = REPO_ROOT / ".pre-commit-config.yaml"
    positional: list[str] = []
    rest = list(argv)
    while rest:
        item = rest.pop(0)
        if item == "--config" and rest:
            config = Path(rest.pop(0))
        elif item.startswith("-"):
            print("usage: commit_check.py [range] [--config FILE]")
            return EXIT_ERROR
        else:
            positional.append(item)
    if len(positional) > 1:
        print("usage: commit_check.py [range] [--config FILE]")
        return EXIT_ERROR

    rule = read_rule(config)
    found = None if positional else event_range(dict(os.environ))
    revision_range = positional[0] if positional else found.revision_range if found else DEFAULT_RANGE
    cwd = Path.cwd()
    protected = protected_refs(cwd)
    if found is not None and found.pushed_ref is not None:
        # A push does not trust the pushed branch itself.
        protected = [ref for ref in protected if ref != found.pushed_ref]
        pushed = found.pushed_ref.removeprefix("refs/remotes/")
        print(f"commit-check: push to {pushed}; its own ref is not used to skip commits")
    names = ", ".join(ref.removeprefix("refs/remotes/") for ref in protected) or "none found"
    print(f"commit-check: protected refs (their commits are skipped): {names}")
    shas = commits(revision_range, cwd, protected)
    print(f"commit-check: range {revision_range}, {len(shas)} non-merge commit(s) not on a protected branch")
    # Decision D31 (review fix C4): the SpecVwr config is read and checked BEFORE the
    # empty-range early-return - an empty range must not hide a broken or an unknown-key
    # config; the config is the decision of the repository, not of the range.
    specvwr = read_specvwr_rules(cwd)
    if specvwr is not None:
        enabled = []
        if specvwr.feature_id is not None:
            enabled.append(f"feature-id-scope ({specvwr.feature_id})")
        if specvwr.trailer_pattern is not None:
            enabled.append("no-ai-co-author")
        print(f"commit-check: optional SpecVwr rules from {SPECVWR_CONFIG}: {', '.join(enabled) or 'none enabled'}")
    else:
        print(f"commit-check: no {SPECVWR_CONFIG}; the optional SpecVwr rules are disabled (the default)")
    if not shas:
        print("commit-check: nothing to check; every commit of the range is already on a protected branch")
        print("checked: 0, failed: 0")
        return EXIT_PASS
    failed = 0
    specvwr_failed = False
    for sha in shas:
        message = message_of(sha, cwd)
        subject = message.splitlines()[0] if message else ""
        optional = specvwr.failures(message) if specvwr is not None else []
        if rule.passes(message) and not optional:
            print(f"ok    {sha[:12]} {subject}")
        else:
            detail = f" ({'; '.join(optional)})" if optional else ""
            print(f"FAIL  {sha[:12]} {subject}{detail}")
            failed += 1
            specvwr_failed = specvwr_failed or bool(optional)
    print(f"checked: {len(shas)}, failed: {failed}")
    if failed:
        print(
            "A subject must be `type(scope)!: subject` or `type: subject` "
            "(.pre-commit-config.yaml, hook conventional-commit)."
        )
        if specvwr_failed:
            print(
                f"The optional SpecVwr rules of {SPECVWR_CONFIG} failed a commit: the feature id as the commit "
                "scope and/or no Co-authored-by trailer for AI assistants (decision D26)."
            )
        return EXIT_FAIL
    return EXIT_PASS


if __name__ == "__main__":
    main_wrapper(main)
