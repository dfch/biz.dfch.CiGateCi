# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""Gate diagrams: the committed SVG renders of diagrams/**/*.puml are complete and up to
date (feat-6-gate-improvement-1-2-0, task 140.100; REQ-005).

What the gate does:

  1. It collects the PlantUML sources of <root>/diagrams and the committed SVG renders
     next to them: diagrams/<dir>/<name>.puml -> diagrams/<dir>/<name>.svg.
  2. It renders every source OFFLINE in the digest-pinned PlantUML container
     PLANTUML_IMAGE of tools/versions.env (the official plantuml/plantuml image on
     Docker Hub). The renderer is the container, without network and with the security
     profile SANDBOX (no !include from the network):

         docker run --rm -i --network none -e PLANTUML_SECURITY_PROFILE=SANDBOX <image> -tsvg -failfast2 -pipe

     with the PlantUML source on stdin and the SVG on stdout. The pin was verified
     2026-12-29 against the real release: the tag 1.2026.10 resolves to the pinned
     digest (docker buildx imagetools inspect), and the container renders a .puml to a
     .svg with --network none. The image fixes PlantUML, Java and the fonts, so every
     computer and CI make the same bytes; only then can the gate compare the bytes.
     Line endings are compared as LF. PNG renders are not checked. Every render carries
     an explicit timeout (RENDER_TIMEOUT_SECONDS, the oasdiff precedent): a render that
     hangs is an operational error (GateError, exit 2; decision D31, review fix G4).
  3. It compares the render with the committed SVG and reports a finding for:
       * a missing SVG (the source has no render),
       * an out of date SVG (the render differs from the committed bytes; stale),
       * an orphaned SVG (a committed SVG without a .puml source).

A repository without diagrams (no diagrams/ folder, or a folder without *.puml and
*.svg) exits 0 with an informational line - the dead-code "no language" pattern. The
exit codes are the house contract: 0 pass, 1 at least one finding, 2 an operational
error (a pin missing, Docker missing, a render failed).

render-diagrams stays the builder, not a gate (the GraphMgr and SpecVwr precedent):
`just render-diagrams` runs this script with --render - it writes the SVGs again and
removes the orphaned SVGs - and has no CI job of its own.

Usage: uv run --frozen python tools/gates/diagrams.py [--root DIR] [--render]
  --root:   the repository to check (default: this repository; the tests use fixture
            trees and runtime-built scratch repos).
  --render: the builder (`just render-diagrams`): write the SVGs again, remove the
            orphaned SVGs; it changes the working tree, the gate never does.
"""

import subprocess
from pathlib import Path

from _lib import (
    EXIT_ERROR,
    EXIT_FAIL,
    EXIT_PASS,
    REPO_ROOT,
    VERSIONS_FILE,
    GateError,
    docker_command,
    main_wrapper,
    read_versions,
    version,
)

USAGE = "usage: diagrams.py [--root DIR] [--render]"
# The render timeout of one source (the oasdiff precedent of breaking_changes.py: a
# hanging render must not hold the gate; decision D31, review fix G4).
RENDER_TIMEOUT_SECONDS = 120


def svg_for(source: Path) -> Path:
    """Return the path of the SVG render of a PlantUML source: <name>.puml -> <name>.svg."""
    return source.with_name(f"{source.name.removesuffix('.puml')}.svg")


def render(source: Path, image: str) -> bytes:
    """Render one PlantUML source to SVG in the pinned container; return the bytes with LF line endings.

    The invocation is recorded in the module docstring (offline: --network none, the
    SANDBOX security profile, the source on stdin via -pipe). The container is started
    per source; docker_command() stops the gate when Docker is not usable.
    """
    command = [
        *docker_command(),
        "run",
        "--rm",
        "-i",
        "--network",
        "none",
        "-e",
        "PLANTUML_SECURITY_PROFILE=SANDBOX",
        image,
        "-tsvg",
        "-failfast2",
        "-pipe",
    ]
    try:
        result = subprocess.run(command, input=source.read_bytes(), capture_output=True, timeout=RENDER_TIMEOUT_SECONDS)
    except subprocess.TimeoutExpired as error:
        raise GateError(
            f"render timed out after {RENDER_TIMEOUT_SECONDS} s: {source.name} (the container hangs; "
            "decision D31, the oasdiff precedent)"
        ) from error
    if result.returncode != 0 or not result.stdout:
        message = result.stderr.decode("utf-8", "replace").strip()
        raise GateError(f"render failed: {source.name}: {message}")
    return result.stdout.replace(b"\r\n", b"\n")


def parse_arguments(argv: list[str]) -> tuple[Path, bool] | None:
    """Return the (root, write) pair, or None if the arguments are wrong."""
    root = REPO_ROOT
    write = False
    rest = list(argv)
    while rest:
        item = rest.pop(0)
        if item == "--root":
            if not rest:
                return None
            root = Path(rest.pop(0)).resolve()
        elif item == "--render":
            write = True
        else:
            return None
    if not root.is_dir():
        raise GateError(f"{root} is not a directory")
    return root, write


def main(argv: list[str]) -> int:
    found = parse_arguments(argv)
    if found is None:
        print(USAGE)
        return EXIT_ERROR
    root, write = found

    diagrams = root / "diagrams"
    sources = sorted(diagrams.rglob("*.puml")) if diagrams.is_dir() else []
    renders = sorted(diagrams.rglob("*.svg")) if diagrams.is_dir() else []
    if not sources and not renders:
        print(f"diagrams: no PlantUML source and no SVG render in {diagrams} (a repository without diagrams passes)")
        return EXIT_PASS

    # The pin is read only when a source must be rendered: a repository with orphaned
    # SVGs and no source is checked without the container.
    image = ""
    if sources:
        versions = read_versions(root / VERSIONS_FILE)
        image = version(versions, "PLANTUML_IMAGE")

    findings = 0
    expected = {svg_for(source) for source in sources}
    for source in sources:
        svg = svg_for(source)
        name = svg.relative_to(root)
        rendered = render(source, image)
        current = svg.read_bytes().replace(b"\r\n", b"\n") if svg.is_file() else None
        if current == rendered:
            print(f"ok          {name}")
        elif write:
            svg.write_bytes(rendered)
            print(f"rendered    {name}")
        else:
            print(f"{'missing' if current is None else 'out of date':<11} {name} (from {source.name})")
            findings += 1
    for svg in renders:
        if svg in expected:
            continue
        if write:
            svg.unlink()
            print(f"removed     {svg.relative_to(root)}")
        else:
            print(f"no source   {svg.relative_to(root)}")
            findings += 1

    print(f"diagrams: {len(sources)} source(s), {len(renders)} render(s), {findings} finding(s)")
    if findings:
        print("The renders are out of date. Run `just render-diagrams` and commit the SVGs.")
        return EXIT_FAIL
    return EXIT_PASS


if __name__ == "__main__":
    main_wrapper(main)
