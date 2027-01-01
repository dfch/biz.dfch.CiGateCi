# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""diagrams: the stale and orphan logic on fixture trees with a stub render, and the real
container render behind the Docker skip marker (feat-6-gate-improvement-1-2-0, task
140.100; ACC-005).

The offline tests stub diagrams.render (the --root seam), so the stale, missing and
orphan findings and the builder are tested without Docker; the container test renders a
small PlantUML source in the pinned container (the GraphMgr test pattern) and carries the
Docker skip marker, so the offline suite stays intact."""

import shutil
import socket
import subprocess
from pathlib import Path

import pytest

from _lib import EXIT_ERROR, EXIT_FAIL, EXIT_PASS, GateError, repo_versions

import diagrams

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "diagrams"
REPO_VERSIONS = repo_versions()

SOURCE = "@startuml\nAlice -> Bob: hello\n@enduml\n"
# The bytes of the fixture renders: up-to-date/orphaned carry RENDER as the committed
# SVG, stale carries STALE (the render differs from the committed bytes).
RENDER = b"<svg><!-- the render of a.puml -->\n</svg>\n"
STALE = b"<svg><!-- an out of date render of a.puml -->\n</svg>\n"


def host_reachable(host: str, port: int = 443) -> bool:
    """True when host:port answers (the container pull needs the network)."""
    try:
        with socket.create_connection((host, port), timeout=3):
            return True
    except OSError:
        return False


def stub_render(monkeypatch: pytest.MonkeyPatch, payload: bytes = RENDER) -> None:
    """Replace the container render with a stub that answers `payload` (offline tests)."""
    monkeypatch.setattr(diagrams, "render", lambda source, image: payload)


def copy_fixture(name: str, tmp_path: Path) -> Path:
    """Copy a fixture tree to the test tmp dir; return the root."""
    root = tmp_path / name
    shutil.copytree(FIXTURES / name, root)
    return root


def test_no_diagrams_tree_passes(capsys: pytest.CaptureFixture[str]):
    # The dead-code "no language" pattern: a repository without diagrams exits 0.
    assert diagrams.main(["--root", str(FIXTURES / "no-diagrams")]) == EXIT_PASS
    assert "a repository without diagrams passes" in capsys.readouterr().out


def test_empty_diagrams_passes(capsys: pytest.CaptureFixture[str]):
    assert diagrams.main(["--root", str(FIXTURES / "empty-diagrams")]) == EXIT_PASS
    assert "a repository without diagrams passes" in capsys.readouterr().out


def test_up_to_date_svg_passes(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]):
    # The good example of the test-gates pattern: the committed SVG is the render.
    stub_render(monkeypatch)
    root = copy_fixture("up-to-date", tmp_path)
    assert diagrams.main(["--root", str(root)]) == EXIT_PASS
    assert "ok" in capsys.readouterr().out


def test_stale_svg_fails(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]):
    # The bad example: the committed SVG differs from the render.
    stub_render(monkeypatch)
    root = copy_fixture("stale", tmp_path)
    assert diagrams.main(["--root", str(root)]) == EXIT_FAIL
    out = capsys.readouterr().out
    assert "out of date" in out
    assert "just render-diagrams" in out


def test_missing_svg_fails(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]):
    stub_render(monkeypatch)
    root = copy_fixture("up-to-date", tmp_path)
    (root / "diagrams" / "demo" / "a.svg").unlink()
    assert diagrams.main(["--root", str(root)]) == EXIT_FAIL
    assert "missing" in capsys.readouterr().out


def test_orphaned_svg_fails(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]):
    # The bad example: a committed SVG without a .puml source.
    stub_render(monkeypatch)
    root = copy_fixture("orphaned", tmp_path)
    assert diagrams.main(["--root", str(root)]) == EXIT_FAIL
    assert "no source" in capsys.readouterr().out


def test_builder_writes_and_removes(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    # The builder (`just render-diagrams`, not a gate): it writes the SVGs again and
    # removes the orphaned SVGs.
    stub_render(monkeypatch)
    root = copy_fixture("orphaned", tmp_path)
    assert diagrams.main(["--root", str(root), "--render"]) == EXIT_PASS
    assert not (root / "diagrams" / "demo" / "extra.svg").exists()
    assert (root / "diagrams" / "demo" / "a.svg").read_bytes() == RENDER
    # A stale SVG is written again by the builder.
    (root / "diagrams" / "demo" / "a.svg").write_bytes(STALE)
    assert diagrams.main(["--root", str(root), "--render"]) == EXIT_PASS
    assert (root / "diagrams" / "demo" / "a.svg").read_bytes() == RENDER
    assert diagrams.main(["--root", str(root)]) == EXIT_PASS


def test_missing_versions_file_is_an_error(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    stub_render(monkeypatch)
    root = copy_fixture("up-to-date", tmp_path)
    (root / "tools" / "versions.env").unlink()
    with pytest.raises(GateError):
        diagrams.main(["--root", str(root)])


def test_missing_plantuml_pin_is_an_error(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    stub_render(monkeypatch)
    root = copy_fixture("up-to-date", tmp_path)
    (root / "tools" / "versions.env").write_text("PYTHON_VERSION=3.14.11\n", encoding="utf-8")
    with pytest.raises(GateError):
        diagrams.main(["--root", str(root)])


def test_usage():
    assert diagrams.main(["--bogus"]) == EXIT_ERROR


# --- the render timeout (the G4 fix, offline: decision D31, the oasdiff precedent) ----------


def test_render_has_an_explicit_timeout(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    # A hanging render is an operational error (GateError, exit 2), never a hold.
    source = tmp_path / "a.puml"
    source.write_text(SOURCE, encoding="utf-8")
    monkeypatch.setattr(diagrams, "docker_command", lambda: ["docker"])

    def hang(command, **kwargs):
        raise subprocess.TimeoutExpired(cmd=command, timeout=kwargs.get("timeout"))

    monkeypatch.setattr(diagrams.subprocess, "run", hang)
    with pytest.raises(GateError, match="render timed out"):
        diagrams.render(source, "image")


def test_render_passes_the_timeout_to_the_container(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    # The timeout is part of the invocation.
    source = tmp_path / "a.puml"
    source.write_text(SOURCE, encoding="utf-8")
    monkeypatch.setattr(diagrams, "docker_command", lambda: ["docker"])
    seen: dict = {}

    def fake_run(command, **kwargs):
        seen.update(kwargs)
        return subprocess.CompletedProcess(command, 0, stdout=b"<svg></svg>", stderr=b"")

    monkeypatch.setattr(diagrams.subprocess, "run", fake_run)
    assert diagrams.render(source, "image") == b"<svg></svg>"
    assert seen["timeout"] == diagrams.RENDER_TIMEOUT_SECONDS


# --- the container render: the pinned PlantUML image, offline (no network) ---------------


def plantuml_ready() -> bool:
    """True when the pinned PlantUML container can render (Docker daemon; image or registry)."""
    if shutil.which("docker") is None:
        return False
    if subprocess.run(["docker", "info"], capture_output=True).returncode != 0:
        return False
    image = REPO_VERSIONS.get("PLANTUML_IMAGE", "")
    if subprocess.run(["docker", "image", "inspect", image], capture_output=True).returncode == 0:
        return True
    return host_reachable("registry-1.docker.io")


requires_plantuml = pytest.mark.skipif(
    not plantuml_ready(),
    reason="Docker or the pinned PlantUML container is not available (the gate renders in the container)",
)


@requires_plantuml
def test_container_render_then_check(tmp_path: Path):
    # The GraphMgr test pattern: the gate fails on the missing SVG, the builder renders
    # it (the pinned container, --network none), the gate passes, a changed SVG is stale.
    root = tmp_path / "repo"
    (root / "diagrams" / "demo").mkdir(parents=True)
    (root / "diagrams" / "demo" / "a.puml").write_text(SOURCE, encoding="utf-8")
    (root / "tools").mkdir()
    (root / "tools" / "versions.env").write_text(
        f"PLANTUML_IMAGE={REPO_VERSIONS['PLANTUML_IMAGE']}\n", encoding="utf-8"
    )
    assert diagrams.main(["--root", str(root)]) == EXIT_FAIL
    assert diagrams.main(["--root", str(root), "--render"]) == EXIT_PASS
    svg = root / "diagrams" / "demo" / "a.svg"
    assert svg.read_bytes().startswith(b"<svg")
    assert diagrams.main(["--root", str(root)]) == EXIT_PASS
    svg.write_bytes(svg.read_bytes().replace(b"hello", b"hallo"))
    assert diagrams.main(["--root", str(root)]) == EXIT_FAIL
    assert diagrams.main(["--root", str(root), "--render"]) == EXIT_PASS


@requires_plantuml
def test_this_repository_passes(capsys: pytest.CaptureFixture[str]):
    # ACC-005: this repository carries no diagrams; the gate passes vacuously.
    assert diagrams.main(["--root", str(diagrams.REPO_ROOT)]) == EXIT_PASS
    assert "a repository without diagrams passes" in capsys.readouterr().out
