# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""The marker gate on good and bad copies (feat-1, ACC-003): check-standard passes on an
intact tree, fails on a changed or missing file, accepts a listed deviation and warns on a
stale one."""

import hashlib
import json

import pytest
from _lib import EXIT_FAIL, EXIT_PASS, GateError

import check_standard


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_tree(root, files, version="1.0.0", deviations="", pin=None):
    """Write `files` {rel: text}, a matching manifest, standard.env and the deviations file."""
    (root / "tools").mkdir(parents=True, exist_ok=True)
    for rel, text in files.items():
        target = root / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
    manifest = {
        "standard_version": version,
        "generated": "2026-01-01T00:00:00Z",
        "files": {rel: f"sha256:{sha(root / rel)}" for rel in files},
    }
    manifest_path = root / "tools" / "standard-manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    env_pin = sha(manifest_path) if pin is None else pin
    (root / "tools" / "standard.env").write_text(
        f"STANDARD_VERSION={version}\nSTANDARD_MANIFEST_SHA256={env_pin}\n", encoding="utf-8"
    )
    (root / "tools" / "standard-deviations.txt").write_text(deviations, encoding="utf-8")
    return root


GOOD = {"tools/gates/lib.py": "pass\n", "justfile": "gate:\n    @echo hi\n"}


def test_pass(tmp_path, capsys):
    build_tree(tmp_path, GOOD)
    assert check_standard.main(["--root", str(tmp_path)]) == EXIT_PASS
    assert "0 drifted" in capsys.readouterr().out


def test_modified_fails(tmp_path):
    build_tree(tmp_path, GOOD)
    (tmp_path / "justfile").write_text("gate:\n    @echo changed\n", encoding="utf-8")
    assert check_standard.main(["--root", str(tmp_path)]) == EXIT_FAIL


def test_missing_fails(tmp_path):
    build_tree(tmp_path, GOOD)
    (tmp_path / "justfile").unlink()
    assert check_standard.main(["--root", str(tmp_path)]) == EXIT_FAIL


def test_deviation_accepts(tmp_path, capsys):
    build_tree(tmp_path, GOOD, deviations="justfile: adapted locally\n")
    (tmp_path / "justfile").write_text("gate:\n    @echo changed\n", encoding="utf-8")
    assert check_standard.main(["--root", str(tmp_path)]) == EXIT_PASS
    assert "accepted" in capsys.readouterr().out


def test_stale_deviation_warns(tmp_path, capsys):
    build_tree(tmp_path, GOOD, deviations="justfile: no longer needed\n")
    out = capsys.readouterr().out
    assert check_standard.main(["--root", str(tmp_path)]) == EXIT_PASS
    assert "stale" in capsys.readouterr().out or "stale" in out


def test_pin_mismatch_fails(tmp_path):
    build_tree(tmp_path, GOOD, pin="0" * 64)
    assert check_standard.main(["--root", str(tmp_path)]) == EXIT_FAIL


def test_missing_manifest_errors(tmp_path):
    (tmp_path / "tools").mkdir(parents=True)
    (tmp_path / "tools" / "standard.env").write_text("STANDARD_VERSION=1.0.0\nSTANDARD_MANIFEST_SHA256=x\n")
    with pytest.raises(GateError):
        check_standard.main(["--root", str(tmp_path)])
