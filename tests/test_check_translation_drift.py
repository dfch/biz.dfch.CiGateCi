# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""check-translation-drift on good and bad fixture trees (feat-4-v1-1-0-betterleaks-gate-
documentation, REQ-006, task 160.140): a clean in-sync tree passes without findings, a
stale variant warns and fails --strict, a variant language the pinned specmgr has no
heading table for is an informational skip that never affects the exit code, duplicate
documents warn (the first one wins), an empty tree is an operational failure, and the
--root seam points the enumeration and the drift tool (SPECMGR_DOCS_DIR) at the fixture
tree.

The heading-table probe is narrowed to ValueError (feat-6-gate-improvement-1-2-0, task
160.140; the exception the pinned specmgr 0.40.0 raises for a language it has no heading
table for, verified 2026-12-29): a ValueError from the resolver stays an informational
skip, but a non-ValueError resolver failure (an internal resolver or packaging error)
propagates - the snippet crashes, the uvx process exits non-zero and the gate exits 2.
The snippet itself runs offline against a stub biz.dfch.specmgr package on PYTHONPATH
(no uvx, no network).

The uvx failure paths (a non-zero exit, a non-JSON stdout, a per-pair error entry) are
driven offline: run_drift_check is fed a fake subprocess.run, and drift_findings is fed
the result entries directly - no real uvx needed. The tree tests that run the pinned
specmgr via uvx (the archive is cached locally and downloadable in CI) carry a uvx skip
marker, so the offline suite stays intact."""

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from _lib import EXIT_ERROR, EXIT_FAIL, EXIT_PASS, GateError

import check_translation_drift

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "check-translation-drift"


def uvx_available() -> bool:
    """True when uvx is installed (the drift check runs the pinned specmgr with it)."""
    return shutil.which("uvx") is not None


requires_uvx = pytest.mark.skipif(
    not uvx_available(), reason="uvx is not installed (the gate runs the pinned specmgr via uvx)"
)


@requires_uvx
def test_clean_tree_passes_without_findings(capsys):
    assert check_translation_drift.main(["--root", str(FIXTURES / "clean")]) == EXIT_PASS
    out = capsys.readouterr().out
    assert "0 finding(s)" in out
    assert not [line for line in out.splitlines() if line.startswith("WARN")]


@requires_uvx
def test_clean_tree_passes_strict():
    assert check_translation_drift.main(["--root", str(FIXTURES / "clean"), "--strict"]) == EXIT_PASS


@requires_uvx
def test_stale_variant_warns_and_passes(capsys):
    assert check_translation_drift.main(["--root", str(FIXTURES / "stale")]) == EXIT_PASS
    assert "stale" in capsys.readouterr().out


@requires_uvx
def test_stale_variant_fails_strict(capsys):
    assert check_translation_drift.main(["--root", str(FIXTURES / "stale"), "--strict"]) == EXIT_FAIL
    assert "stale" in capsys.readouterr().out


@requires_uvx
def test_unsupported_language_is_an_informational_skip(capsys):
    assert check_translation_drift.main(["--root", str(FIXTURES / "unsupported")]) == EXIT_PASS
    out = capsys.readouterr().out
    assert any(line.startswith("INFO") and "language it:" in line for line in out.splitlines())
    assert "1 informational skip(s)" in out
    assert not [line for line in out.splitlines() if line.startswith("WARN")]


@requires_uvx
def test_unsupported_language_does_not_affect_strict():
    assert check_translation_drift.main(["--root", str(FIXTURES / "unsupported"), "--strict"]) == EXIT_PASS


def test_duplicate_documents_warn_and_pass(monkeypatch, capsys):
    monkeypatch.setattr(check_translation_drift, "run_drift_check", lambda root, specmgr, pairs: ([], [], 0))
    assert check_translation_drift.main(["--root", str(FIXTURES / "duplicates")]) == EXIT_PASS
    out = capsys.readouterr().out
    assert "duplicate EN document" in out
    assert "duplicate de variant" in out


def test_duplicate_documents_fail_strict(monkeypatch):
    monkeypatch.setattr(check_translation_drift, "run_drift_check", lambda root, specmgr, pairs: ([], [], 0))
    assert check_translation_drift.main(["--root", str(FIXTURES / "duplicates"), "--strict"]) == EXIT_FAIL


def test_empty_tree_is_an_error():
    with pytest.raises(GateError, match="no EN document"):
        check_translation_drift.main(["--root", str(FIXTURES / "empty")])


def test_bad_usage_is_an_error():
    assert check_translation_drift.main(["--bogus"]) == EXIT_ERROR


def test_bad_root_is_an_error(tmp_path):
    with pytest.raises(GateError):
        check_translation_drift.main(["--root", str(tmp_path / "missing")])


def test_run_drift_check_sends_the_pairs_and_the_docs_dir(monkeypatch):
    captured: dict[str, object] = {}

    def fake_run(command, **kwargs):
        captured.update(kwargs)
        captured["command"] = command
        return subprocess.CompletedProcess(command, returncode=0, stdout=json.dumps([]), stderr="")

    monkeypatch.setattr(subprocess, "run", fake_run)
    warnings, infos, skipped = check_translation_drift.run_drift_check(
        Path("/repo"), "0.40.0", [("txt", "doc-id", "de")]
    )
    assert (warnings, infos, skipped) == ([], [], 0)
    assert json.loads(str(captured["input"])) == [{"type": "txt", "id": "doc-id", "language": "de"}]
    assert captured["env"]["SPECMGR_DOCS_DIR"] == "/repo/docs"
    # The snippet travels as the -c argument and probes the heading table before the tool call.
    assert captured["command"][-2] == "-c"
    assert "resolve_heading_table" in str(captured["command"][-1])


def test_uvx_nonzero_exit_is_an_error(monkeypatch):
    def fake_run(command, **kwargs):
        return subprocess.CompletedProcess(command, returncode=3, stdout="", stderr="boom")

    monkeypatch.setattr(subprocess, "run", fake_run)
    with pytest.raises(GateError, match="exit 3"):
        check_translation_drift.run_drift_check(Path("."), "0.40.0", [("txt", "doc-id", "de")])


def test_uvx_non_json_stdout_is_an_error(monkeypatch):
    def fake_run(command, **kwargs):
        return subprocess.CompletedProcess(command, returncode=0, stdout="not json", stderr="")

    monkeypatch.setattr(subprocess, "run", fake_run)
    with pytest.raises(GateError, match="no JSON"):
        check_translation_drift.run_drift_check(Path("."), "0.40.0", [("txt", "doc-id", "de")])


def test_per_pair_error_entry_is_a_warn_line():
    results = [{"type": "txt", "id": "doc-id", "language": "de", "error": "TxtNotFoundError: not found"}]
    warnings, infos, skipped = check_translation_drift.drift_findings(results)
    assert warnings == ["WARN  txt doc-id (de): the drift tool raised: TxtNotFoundError: not found"]
    assert infos == []
    assert skipped == 0


def test_skipped_entry_is_an_info_line_and_never_a_finding():
    results = [{"type": "txt", "id": "doc-id", "language": "it", "skipped": "ValueError: no heading-mapping table"}]
    warnings, infos, skipped = check_translation_drift.drift_findings(results)
    assert warnings == []
    assert len(infos) == 1 and infos[0].startswith("INFO")
    assert skipped == 1


def test_structural_and_stale_entries_are_warn_lines():
    results = [
        {
            "type": "txt",
            "id": "doc-id",
            "language": "de",
            "result": {
                "structural": [{"kind": "missing", "message": "missing section"}],
                "stale": True,
                "source_updated": "2026-12-02",
                "variant_updated": "2026-12-01",
                "staleness_error": None,
            },
        }
    ]
    warnings, infos, skipped = check_translation_drift.drift_findings(results)
    assert len(warnings) == 2
    assert any("missing: missing section" in line for line in warnings)
    assert any("stale:" in line for line in warnings)
    assert infos == []
    assert skipped == 0


# The snippet tests of the narrowed probe (feat-6-gate-improvement-1-2-0, task 160.140):
# DRIFT_SNIPPET runs against a stub biz.dfch.specmgr package on PYTHONPATH - the two
# functions it imports (the heading-table resolver and the drift tool) are the test's
# stubs, so the probe branches run offline (no uvx, no network).
STUB_PACKAGES = (
    "biz",
    "biz/dfch",
    "biz/dfch/specmgr",
    "biz/dfch/specmgr/general",
    "biz/dfch/specmgr/general/models",
    "biz/dfch/specmgr/general/tools",
)


def make_stub_specmgr(tmp_path: Path, resolver_body: str, tool_body: str) -> Path:
    """Build the fake biz.dfch.specmgr package tree for PYTHONPATH; the two function
    bodies are the stub (the resolver body decides the branch under test)."""
    root = tmp_path / "site"
    for package in STUB_PACKAGES:
        (root / package).mkdir(parents=True, exist_ok=True)
        (root / package / "__init__.py").write_text("", encoding="utf-8")
    (root / "biz/dfch/specmgr/general/models/heading_table.py").write_text(
        "def resolve_heading_table(language):\n" + resolver_body, encoding="utf-8"
    )
    (root / "biz/dfch/specmgr/general/tools/check_translation_drift.py").write_text(
        "def check_translation_drift(type, id, language):\n" + tool_body, encoding="utf-8"
    )
    return root


def run_snippet(stub_root: Path, pairs: list[dict[str, str]]) -> subprocess.CompletedProcess[str]:
    """Run DRIFT_SNIPPET with the stub package: the pair list goes in on stdin, one JSON
    object per pair comes back on stdout (the snippet's own contract)."""
    environment = {**os.environ, "PYTHONPATH": str(stub_root)}
    return subprocess.run(
        [sys.executable, "-c", check_translation_drift.DRIFT_SNIPPET],
        input=json.dumps(pairs),
        capture_output=True,
        text=True,
        env=environment,
    )


def test_snippet_skips_a_language_without_a_heading_table(tmp_path):
    """The probe catches ValueError - the verified no-table exception of the pinned
    specmgr - and the pair stays an informational skip (the 'it'-language behaviour)."""
    stub = make_stub_specmgr(
        tmp_path,
        resolver_body="    raise ValueError('no heading-mapping table for language')\n",
        tool_body="    raise AssertionError('the stub tool must not run for an unsupported language')\n",
    )
    completed = run_snippet(stub, [{"type": "txt", "id": "doc-id", "language": "it"}])
    assert completed.returncode == 0, completed.stderr
    entries = json.loads(completed.stdout)
    assert entries == [
        {
            "type": "txt",
            "id": "doc-id",
            "language": "it",
            "skipped": "ValueError: no heading-mapping table for language",
        }
    ]
    warnings, infos, skipped = check_translation_drift.drift_findings(entries)
    assert warnings == []
    assert skipped == 1
    assert len(infos) == 1 and infos[0].startswith("INFO")


@pytest.mark.parametrize(
    "raised",
    ["RuntimeError('a resolver broke')", "ImportError('the packaging is broken')"],
)
def test_snippet_fails_loudly_on_an_unexpected_resolver_error(tmp_path, raised):
    """A non-ValueError resolver failure is NOT an informational skip: the snippet
    crashes, the process exits non-zero (run_drift_check turns that into a GateError -
    exit 2, the house contract; the chain is tested below)."""
    stub = make_stub_specmgr(
        tmp_path,
        resolver_body=f"    raise {raised}\n",
        tool_body="    raise AssertionError('the stub tool must not run')\n",
    )
    completed = run_snippet(stub, [{"type": "txt", "id": "doc-id", "language": "it"}])
    assert completed.returncode != 0
    assert raised.split("(")[0] in completed.stderr  # the error type names the crash
    assert "skipped" not in completed.stdout


def test_run_drift_check_fails_loudly_when_the_probe_breaks(tmp_path, monkeypatch):
    """Task 160.140 end to end: a resolver that breaks with a non-ValueError crashes the
    snippet, the process exits non-zero, and run_drift_check raises GateError - the gate
    fails loudly, it does not skip. The uvx command is redirected to the stub run."""
    stub = make_stub_specmgr(
        tmp_path,
        resolver_body="    raise RuntimeError('a resolver broke')\n",
        tool_body="    raise AssertionError('the stub tool must not run')\n",
    )
    real_run = subprocess.run

    def redirect(command, **kwargs):
        environment = {**kwargs["env"], "PYTHONPATH": str(stub)}
        return real_run(
            [sys.executable, "-c", command[-1]],
            input=kwargs["input"],
            capture_output=True,
            text=True,
            env=environment,
        )

    monkeypatch.setattr(subprocess, "run", redirect)
    with pytest.raises(GateError, match="the uvx drift check failed"):
        check_translation_drift.run_drift_check(Path("."), "0.40.0", [("txt", "doc-id", "it")])


def test_snippet_keeps_a_drift_tool_error_a_per_pair_warn_entry(tmp_path):
    """The boundary of the narrowing: only the heading-table probe is narrowed - a
    per-pair error of the drift TOOL stays a WARN finding (the feat-4 design: the catch
    around the tool call is broad by design), never an informational skip, never a crash."""
    stub = make_stub_specmgr(
        tmp_path,
        resolver_body="    return {}\n",
        tool_body="    raise RuntimeError('the drift tool broke internally')\n",
    )
    completed = run_snippet(stub, [{"type": "txt", "id": "doc-id", "language": "de"}])
    assert completed.returncode == 0, completed.stderr
    entries = json.loads(completed.stdout)
    assert "error" in entries[0]
    assert "skipped" not in entries[0]
    warnings, infos, skipped = check_translation_drift.drift_findings(entries)
    assert len(warnings) == 1 and warnings[0].startswith("WARN")
    assert infos == []
    assert skipped == 0
