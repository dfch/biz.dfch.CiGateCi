# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""check-branch-flow: the branch model on event-context fixtures and a local API stand-in
(feat-6-gate-improvement-1-2-0, task 140.110; ACC-006).

The gate takes the pull request number and the repository from the event payload of
GitHub Actions and reads the current base and head (refs and repositories) from the REST
API (the GraphMgr precedent). The tests write such a payload and serve the API from a
local HTTP server (`fake_api`; $GITHUB_API_URL points to it), so the suite is offline and
env/JSON driven. fixtures/branch-flow/ holds full event payloads; the prefix of the file
name is the expected result (pass-* or fail-*). The operational failures (a missing event
context, a missing token, an API error) are GateError, which is the exit-2 path of the
house contract (main_wrapper)."""

import json
import threading
from collections.abc import Iterator
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

import pytest

from _lib import EXIT_ERROR, EXIT_FAIL, EXIT_PASS, GateError

import check_branch_flow

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "branch-flow"
PAYLOADS = sorted(FIXTURES.glob("*.json"))
REPO = "dfch/biz.dfch.CiGateCi"
FORK = "contributor/biz.dfch.CiGateCi"
TOKEN = "test-token"
NUMBER = 7
# branch-flow.yml uses pull_request_target (task 140.110); the gate also takes pull_request.
EVENT = "pull_request_target"

CASES = [
    ("release/1.2.0", "main", EXIT_PASS),
    ("feat-x", "main", EXIT_FAIL),
    ("dev", "main", EXIT_FAIL),
    ("release/", "main", EXIT_FAIL),
    ("feat-x", "dev", EXIT_PASS),
    ("hotfix-x", "release/1.2.0", EXIT_PASS),
]


class FakeApi:
    """A local stand-in for `GET /repos/{owner}/{repo}/pulls/{number}` of the REST API."""

    def __init__(self) -> None:
        # path -> (HTTP status, body); a path that is not here answers 404.
        self.answers: dict[str, tuple[int, bytes]] = {}
        self.requests: list[tuple[str, str | None]] = []
        api = self

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self) -> None:
                api.requests.append((self.path, self.headers.get("Authorization")))
                status, body = api.answers.get(self.path, (404, b'{"message": "Not Found"}'))
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, *args: Any) -> None:
                pass

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.url = f"http://127.0.0.1:{self.server.server_address[1]}"
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def serve(self, pull: dict[str, Any] | None, status: int = 200, raw: bytes | None = None) -> None:
        """Answer the pull request NUMBER of REPO with this object (or the raw body)."""
        body = raw if raw is not None else json.dumps(pull).encode("utf-8")
        self.answers[f"/repos/{REPO}/pulls/{NUMBER}"] = (status, body)

    def close(self) -> None:
        self.server.shutdown()
        self.server.server_close()


@pytest.fixture
def fake_api(monkeypatch: pytest.MonkeyPatch) -> Iterator[FakeApi]:
    """The fake API with $GITHUB_API_URL and $GITHUB_TOKEN set for the gate."""
    api = FakeApi()
    monkeypatch.setenv("GITHUB_API_URL", api.url)
    monkeypatch.setenv("GITHUB_TOKEN", TOKEN)
    yield api
    api.close()


def pull_request(head: str, base: str, head_repo: str | None = REPO) -> dict[str, Any]:
    """A pull request object as the payload and the REST API have it."""
    return {
        "number": NUMBER,
        "base": {"ref": base, "sha": "a" * 40, "repo": {"full_name": REPO}},
        "head": {"ref": head, "sha": "b" * 40, "repo": {"full_name": head_repo} if head_repo else None},
    }


def write_event(tmp_path: Path, payload: dict[str, Any], name: str = EVENT) -> Path:
    """Write an event payload as GitHub Actions does and point the gate at it."""
    path = tmp_path / "event.json"
    path.write_text(json.dumps(payload), encoding="utf-8")
    return path


def use_env(monkeypatch: pytest.MonkeyPatch, name: str, path: Path | None) -> None:
    """Set the event environment of the gate (a None path removes GITHUB_EVENT_PATH)."""
    monkeypatch.setenv("GITHUB_EVENT_NAME", name)
    if path is None:
        monkeypatch.delenv("GITHUB_EVENT_PATH", raising=False)
    else:
        monkeypatch.setenv("GITHUB_EVENT_PATH", str(path))


def pull_request_env(
    tmp_path: Path, api: FakeApi, head: str, base: str, head_repo: str | None = REPO, name: str = EVENT
) -> Path:
    """Write a pull request payload and serve the same pull request from the fake API."""
    pull = pull_request(head, base, head_repo)
    api.serve(pull)
    return write_event(tmp_path, {"number": NUMBER, "pull_request": pull, "repository": {"full_name": REPO}}, name)


EVENT_NAMES = ["pull_request_target", "pull_request"]


@pytest.mark.parametrize("name", EVENT_NAMES)
@pytest.mark.parametrize(("head", "base", "code"), CASES, ids=[f"{head}->{base}" for head, base, _ in CASES])
def test_pull_request_event(
    head: str,
    base: str,
    code: int,
    name: str,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    fake_api: FakeApi,
) -> None:
    use_env(monkeypatch, name, pull_request_env(tmp_path, fake_api, head, base, name=name))
    assert check_branch_flow.main([]) == code


@pytest.mark.parametrize(("head", "base", "code"), CASES, ids=[f"{head}->{base}" for head, base, _ in CASES])
def test_simulated_pull_request(head: str, base: str, code: int, monkeypatch: pytest.MonkeyPatch) -> None:
    """The local simulation needs no API and no token."""
    monkeypatch.delenv("GITHUB_TOKEN", raising=False)
    assert check_branch_flow.main(["--base", base, "--head", head]) == code


@pytest.mark.parametrize("path", PAYLOADS, ids=[path.stem for path in PAYLOADS])
def test_event_payload(path: Path, monkeypatch: pytest.MonkeyPatch, fake_api: FakeApi) -> None:
    """The fixture payloads, with the API answering the same pull request as the payload."""
    payload = json.loads(path.read_text(encoding="utf-8"))
    fake_api.serve(payload["pull_request"])
    use_env(monkeypatch, EVENT, path)
    expected = EXIT_PASS if path.name.startswith("pass-") else EXIT_FAIL
    assert check_branch_flow.main([]) == expected


def test_edited_event_checks_the_current_base(monkeypatch: pytest.MonkeyPatch, fake_api: FakeApi) -> None:
    """A base changed from dev to main is checked against main, the base of the pull request now."""
    path = FIXTURES / "fail-edited-base-changed-to-main.json"
    fake_api.serve(json.loads(path.read_text(encoding="utf-8"))["pull_request"])
    use_env(monkeypatch, EVENT, path)
    pull = check_branch_flow.pull_request_from_event(
        {
            "GITHUB_EVENT_NAME": EVENT,
            "GITHUB_EVENT_PATH": str(path),
            "GITHUB_API_URL": fake_api.url,
            "GITHUB_TOKEN": TOKEN,
        }
    )
    assert pull is not None
    assert (pull.base, pull.base_from) == ("main", "dev")
    assert check_branch_flow.main([]) == EXIT_FAIL


def test_stale_payload_base_dev_with_current_base_main_fails(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, fake_api: FakeApi
) -> None:
    """The payload says feat-x -> dev, but the base is main now (a re-run after a base change)."""
    use_env(monkeypatch, EVENT, pull_request_env(tmp_path, fake_api, "feat-x", "dev"))
    fake_api.serve(pull_request("feat-x", "main"))
    assert check_branch_flow.main([]) == EXIT_FAIL


def test_stale_payload_head_repository_is_not_trusted(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, fake_api: FakeApi
) -> None:
    """The repositories come from the API too: a payload with the own repository does not hide a fork."""
    use_env(monkeypatch, EVENT, pull_request_env(tmp_path, fake_api, "release/1.2.0", "main"))
    fake_api.serve(pull_request("release/1.2.0", "main", head_repo=FORK))
    assert check_branch_flow.main([]) == EXIT_FAIL


def test_current_base_dev_after_a_payload_base_main_passes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, fake_api: FakeApi
) -> None:
    use_env(monkeypatch, EVENT, pull_request_env(tmp_path, fake_api, "feat-x", "main"))
    fake_api.serve(pull_request("feat-x", "dev"))
    assert check_branch_flow.main([]) == EXIT_PASS


API_ERRORS = [
    ("not-found", 404, None),
    ("server-error", 500, None),
    ("no-json", 200, b"<html>"),
    ("other-pull-request", 200, json.dumps({"number": NUMBER + 1}).encode("utf-8")),
    ("no-refs", 200, json.dumps({"number": NUMBER, "base": {}, "head": {}}).encode("utf-8")),
]


@pytest.mark.parametrize(("status", "raw"), [(s, r) for _, s, r in API_ERRORS], ids=[i for i, _, _ in API_ERRORS])
def test_api_error_fails_closed(
    status: int,
    raw: bytes | None,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    fake_api: FakeApi,
) -> None:
    """Every API failure is a GateError: the gate fails closed (exit 2)."""
    use_env(monkeypatch, EVENT, pull_request_env(tmp_path, fake_api, "release/1.2.0", "main"))
    fake_api.serve(None, status=status, raw=raw if raw is not None else b'{"message": "error"}')
    with pytest.raises(GateError):
        check_branch_flow.main([])


def test_without_a_token_fails_closed(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, fake_api: FakeApi) -> None:
    """No GITHUB_TOKEN: the gate fails closed (exit 2) without touching the API."""
    use_env(monkeypatch, EVENT, pull_request_env(tmp_path, fake_api, "release/1.2.0", "main"))
    monkeypatch.delenv("GITHUB_TOKEN")
    with pytest.raises(GateError, match="GITHUB_TOKEN is not set"):
        check_branch_flow.main([])
    assert fake_api.requests == []


def test_unreachable_api_fails_closed(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, fake_api: FakeApi) -> None:
    use_env(monkeypatch, EVENT, pull_request_env(tmp_path, fake_api, "release/1.2.0", "main"))
    url = fake_api.url
    fake_api.close()
    monkeypatch.setenv("GITHUB_API_URL", url)
    with pytest.raises(GateError, match="failed"):
        check_branch_flow.main([])


@pytest.mark.parametrize("name", ["pull_request_target", "pull_request", "push"])
def test_event_without_a_payload_fails_closed(name: str, monkeypatch: pytest.MonkeyPatch) -> None:
    """A pull request or push event whose payload is missing is an error, not a pass."""
    use_env(monkeypatch, name, None)
    with pytest.raises(GateError, match="GITHUB_EVENT_PATH is not set"):
        check_branch_flow.main([])


@pytest.mark.parametrize("name", ["pull_request_target", "pull_request", "push"])
@pytest.mark.parametrize("content", ["", "{not json", "[]"], ids=["empty", "broken", "not-an-object"])
def test_unreadable_payload_fails_closed(
    name: str, content: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = tmp_path / "event.json"
    path.write_text(content, encoding="utf-8")
    use_env(monkeypatch, name, path)
    with pytest.raises(GateError):
        check_branch_flow.main([])


def test_missing_payload_file_fails_closed(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    use_env(monkeypatch, EVENT, tmp_path / "missing.json")
    with pytest.raises(GateError):
        check_branch_flow.main([])


def test_pull_request_event_without_a_number_fails_closed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, fake_api: FakeApi
) -> None:
    pull = pull_request("release/1.2.0", "main")
    del pull["number"]
    use_env(monkeypatch, EVENT, write_event(tmp_path, {"pull_request": pull, "repository": {"full_name": REPO}}))
    with pytest.raises(GateError, match="no pull request number"):
        check_branch_flow.main([])


def test_fork_release_branch_into_main_fails(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, fake_api: FakeApi
) -> None:
    use_env(monkeypatch, EVENT, pull_request_env(tmp_path, fake_api, "release/1.2.0", "main", head_repo=FORK))
    assert check_branch_flow.main([]) == EXIT_FAIL


def test_head_without_a_repository_into_main_fails(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, fake_api: FakeApi
) -> None:
    """A deleted fork has `head.repo` null; the gate cannot confirm the repository, so it fails."""
    use_env(monkeypatch, EVENT, pull_request_env(tmp_path, fake_api, "release/1.2.0", "main", head_repo=None))
    assert check_branch_flow.main([]) == EXIT_FAIL


def test_fork_into_dev_passes(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, fake_api: FakeApi) -> None:
    use_env(monkeypatch, EVENT, pull_request_env(tmp_path, fake_api, "feat-x", "dev", head_repo=FORK))
    assert check_branch_flow.main([]) == EXIT_PASS


SIMULATED_REPOS = [
    ("release/1.2.0", "main", REPO, EXIT_PASS),
    ("release/1.2.0", "main", FORK, EXIT_FAIL),
    ("feat-x", "main", REPO, EXIT_FAIL),
    ("feat-x", "dev", FORK, EXIT_PASS),
]


@pytest.mark.parametrize(
    ("head", "base", "head_repo", "code"),
    SIMULATED_REPOS,
    ids=[f"{repo}:{head}->{base}" for head, base, repo, _ in SIMULATED_REPOS],
)
def test_simulated_pull_request_with_repositories(head: str, base: str, head_repo: str, code: int) -> None:
    args = ["--base", base, "--head", head, "--base-repo", REPO, "--head-repo", head_repo]
    assert check_branch_flow.main(args) == code


def test_simulated_pull_request_without_repositories_is_in_the_base_repository() -> None:
    assert check_branch_flow.main(["--base", "main", "--head", "release/1.2.0"]) == EXIT_PASS


def test_push_event_passes(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    payload = {"ref": "refs/heads/main", "before": "a" * 40, "after": "b" * 40}
    use_env(monkeypatch, "push", write_event(tmp_path, payload, name="push"))
    assert check_branch_flow.main([]) == EXIT_PASS


def test_other_event_passes(monkeypatch: pytest.MonkeyPatch) -> None:
    """C6 (review fix): an event that is not a pull request and not a push passes - there
    is no pull request to check (the docstring's "any other event" branch)."""
    use_env(monkeypatch, "schedule", None)
    assert check_branch_flow.main([]) == EXIT_PASS


def test_repository_falls_back_to_github_repository(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, fake_api: FakeApi
) -> None:
    """C6 (review fix): a payload without `repository` uses $GITHUB_REPOSITORY (the
    gate's fallback, repository_of)."""
    pull = pull_request("release/1.2.0", "main")
    fake_api.serve(pull)
    use_env(monkeypatch, EVENT, write_event(tmp_path, {"number": NUMBER, "pull_request": pull}))
    monkeypatch.setenv("GITHUB_REPOSITORY", REPO)
    assert check_branch_flow.main([]) == EXIT_PASS


def test_invalid_github_repository_fails_closed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, fake_api: FakeApi
) -> None:
    """The fallback name is checked like the payload one: an invalid name fails closed."""
    pull = pull_request("release/1.2.0", "main")
    use_env(monkeypatch, EVENT, write_event(tmp_path, {"number": NUMBER, "pull_request": pull}))
    monkeypatch.setenv("GITHUB_REPOSITORY", "a/b/../c")
    with pytest.raises(GateError, match="no valid repository name"):
        check_branch_flow.main([])


def test_local_run_without_an_event_passes(monkeypatch: pytest.MonkeyPatch) -> None:
    """A local run has no event: the gate passes (the GraphMgr precedent)."""
    monkeypatch.delenv("GITHUB_EVENT_NAME", raising=False)
    monkeypatch.delenv("GITHUB_EVENT_PATH", raising=False)
    assert check_branch_flow.main([]) == EXIT_PASS


WRONG_ARGUMENTS = [
    ["--base", "main"],
    ["--head", "x"],
    ["--other"],
    ["--base", "a", "--base", "b"],
    ["--base-repo", "a/b", "--head-repo", "c/d"],
    ["--base", "main", "--head", "x", "--head-repo", "c/d"],
    ["--base", "main", "--head", "x", "--base-repo"],
]


@pytest.mark.parametrize("args", WRONG_ARGUMENTS)
def test_wrong_arguments_are_an_error(args: list[str]) -> None:
    assert check_branch_flow.main(args) == EXIT_ERROR


def test_invalid_repository_name_is_an_error(tmp_path: Path) -> None:
    payload = {"number": NUMBER, "pull_request": pull_request("x", "main"), "repository": {"full_name": "a/b/../c"}}
    path = write_event(tmp_path, payload)
    with pytest.raises(GateError, match="no valid repository name"):
        check_branch_flow.pull_request_from_event(
            {
                "GITHUB_EVENT_NAME": EVENT,
                "GITHUB_EVENT_PATH": str(path),
                "GITHUB_TOKEN": TOKEN,
            }
        )
