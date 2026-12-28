# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""check-translation-drift on good and bad fixture trees (feat-4-v1-1-0-betterleaks-gate-
documentation, REQ-006, task 160.140): a clean in-sync tree passes without findings, a
stale variant warns and fails --strict, a variant language the pinned specmgr has no
heading table for is an informational skip that never affects the exit code, duplicate
documents warn (the first one wins), an empty tree is an operational failure, and the
--root seam points the enumeration and the drift tool (SPECMGR_DOCS_DIR) at the fixture
tree.

The uvx failure paths (a non-zero exit, a non-JSON stdout, a per-pair error entry) are
driven offline: run_drift_check is fed a fake subprocess.run, and drift_findings is fed
the result entries directly - no real uvx needed. The tree tests that run the pinned
specmgr via uvx (the archive is cached locally and downloadable in CI) carry a uvx skip
marker, so the offline suite stays intact."""

import json
import shutil
import subprocess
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
