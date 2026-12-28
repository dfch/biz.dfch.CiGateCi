# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""Diagnostic verify-tools: the tool versions installed on this machine against
tools/versions.env (feat-4-v1-1-0-betterleaks-gate-documentation, REQ-007).

Every tool of the design-notes enumeration is probed with the command verified against the
pinned tool before the recipe was wired (task 120.110): uv, just and pre-commit answer
`--version` ("uv 0.13.17 (...)", "just 1.60.0", "pre-commit 4.7.0"); reuse and zizmor are
resolved with uvx and answer `--version` ("reuse, version 6.3.0", "zizmor 1.33.1");
specmgr lives under the `version` subcommand -- `specmgr --version` does not exist and
exits 2, verified against the pinned 0.40.0, which prints exactly "0.40.0"; the container
images of versions.env are compared with `docker image inspect` (the digest of the pin
against the digest of the local image). PYTHON_VERSION is not probed: the setup action
installs Python through uv, and the .python-version file that carries it is compared by
check-pins.

A tool that is not installed, an image that is not pulled, or a probe that cannot resolve
a version is reported and SKIPPED (the design notes: the TSK wording is "installed tool
versions"); only a version MISMATCH is a finding and exits 1. Exit 2 is reserved for an
operational failure of the recipe itself (tools/versions.env unreadable). The CI job runs
it after the setup action, which installs only uv and just, so it proves exactly those two
pins end to end; on a dev machine the remaining keys are checked where they resolve.

Usage: uv run --frozen python tools/gates/verify_tools.py [--root DIR]
  --root: the folder whose tools/versions.env is compared (default: this repository; the
    tests use fixture environments).
"""

import os
import re
import shutil
import subprocess
from pathlib import Path

from _lib import (
    EXIT_ERROR,
    EXIT_FAIL,
    EXIT_PASS,
    REPO_ROOT,
    UTF8_ENV,
    VERSIONS_FILE,
    GateError,
    main_wrapper,
    read_versions,
    version,
)

MATCH = "MATCH"
MISMATCH = "MISMATCH"
SKIPPED = "SKIPPED"

# The first version token (1.2 or 1.2.3) of a probe output: the probes print the version
# after the tool name (uv, just, pre-commit, zizmor), after "version" (reuse) or alone
# (specmgr version); the first token of the first line that has one is the version.
VERSION_TOKEN = re.compile(r"\d+\.\d+(?:\.\d+)*")

# The image pin `<name>:<tag>@sha256:<64 hex>` (the form check-pins enforces).
IMAGE_PIN = re.compile(r"^(?P<ref>[^@]+)@(?P<digest>sha256:[0-9a-f]{64})$")
LOCAL_DIGEST = re.compile(r"sha256:[0-9a-f]{64}")


def first_version(output: str) -> str | None:
    """Return the first version token of a probe output, or None when it has none."""
    for line in output.splitlines():
        match = VERSION_TOKEN.search(line)
        if match:
            return match.group(0)
    return None


def run_capture(command: list[str]) -> subprocess.CompletedProcess[str] | None:
    """Run a probe and capture its output; None when the tool is not installed."""
    environment = {**os.environ, **UTF8_ENV}
    try:
        return subprocess.run(command, capture_output=True, text=True, env=environment)
    except OSError:
        return None


def check_tool(key: str, pin: str, command: list[str]) -> tuple[str, str]:
    """Probe one tool with its verified command and compare the version with the pin."""
    completed = run_capture(command)
    if completed is None:
        return SKIPPED, f"{command[0]} is not installed"
    if completed.returncode != 0:
        lines = (completed.stderr or completed.stdout).strip().splitlines()
        reason = lines[-1] if lines else f"exit {completed.returncode}"
        return SKIPPED, f"the probe failed ({reason})"
    found = first_version(completed.stdout)
    if found is None:
        return SKIPPED, f"cannot parse a version from the probe output {completed.stdout!r}"
    if found != pin:
        return MISMATCH, f"found {found}, but {key} pins {pin}"
    return MATCH, f"{found} == {pin}"


def docker_ready() -> list[str] | None:
    """Return the Docker command, or None when Docker is not usable (a skip, not an error)."""
    docker = shutil.which("docker")
    if docker is None:
        return None
    probe = subprocess.run([docker, "info"], capture_output=True)
    return [docker] if probe.returncode == 0 else None


def check_image(key: str, pin: str, docker: list[str] | None) -> tuple[str, str]:
    """Compare an image pin with the local Docker images (the digest is the control)."""
    if docker is None:
        return SKIPPED, "Docker is not installed or the daemon is not running"
    match = IMAGE_PIN.fullmatch(pin)
    if match is None:
        return SKIPPED, f"the pin {pin} is not `<name>:<tag>@sha256:<64 hex>` (check-pins reports it)"
    reference, digest = match.group("ref"), match.group("digest")
    tagged = subprocess.run([*docker, "image", "inspect", reference], capture_output=True, text=True)
    if tagged.returncode == 0:
        digests = subprocess.run(
            [*docker, "image", "inspect", reference, "--format", "{{.RepoDigests}}"],
            capture_output=True,
            text=True,
        ).stdout
        local = LOCAL_DIGEST.findall(digests)
        if digest in local:
            return MATCH, f"the local image {reference} has the pinned digest"
        if not local:
            return MISMATCH, f"the local image {reference} has no digest, but the pin is {pin}"
        return MISMATCH, f"the local image {reference} is {local[0]}, but the pin is {pin}"
    exact = subprocess.run([*docker, "image", "inspect", pin], capture_output=True, text=True)
    if exact.returncode == 0:
        return MATCH, f"the image {pin} is present locally (pulled by digest)"
    return SKIPPED, f"the image {reference} is not pulled locally"


def tool_probes(versions: dict[str, str]) -> list[tuple[str, str, list[str]]]:
    """Return (key, pin, command) for every tool probe; the commands are the ones verified
    against the pinned tools (the module docstring names the verified output format)."""
    specmgr = version(versions, "SPECMGR_VERSION")
    reuse = version(versions, "REUSE_VERSION")
    zizmor = version(versions, "ZIZMOR_VERSION")
    return [
        ("UV_VERSION", version(versions, "UV_VERSION"), ["uv", "--version"]),
        ("JUST_VERSION", version(versions, "JUST_VERSION"), ["just", "--version"]),
        (
            "PRE_COMMIT_VERSION",
            version(versions, "PRE_COMMIT_VERSION"),
            ["pre-commit", "--version"],
        ),
        (
            "SPECMGR_VERSION",
            specmgr,
            ["uvx", "--quiet", "--from", f"biz-dfch-specmgr[mcp]=={specmgr}", "specmgr", "version"],
        ),
        (
            "REUSE_VERSION",
            reuse,
            ["uvx", "--quiet", "--from", f"reuse[charset-normalizer]=={reuse}", "reuse", "--version"],
        ),
        (
            "ZIZMOR_VERSION",
            zizmor,
            ["uvx", "--quiet", f"zizmor=={zizmor}", "zizmor", "--version"],
        ),
    ]


def image_keys(versions: dict[str, str]) -> list[str]:
    """Return the keys of every container image pin of versions.env, sorted."""
    return sorted(key for key in versions if key.endswith("_IMAGE"))


def main(argv: list[str]) -> int:
    root = REPO_ROOT
    if argv[:1] == ["--root"] and len(argv) == 2:
        root = Path(argv[1]).resolve()
        if not root.is_dir():
            raise GateError(f"{root} is not a directory")
    elif argv:
        print("usage: verify_tools.py [--root DIR]")
        return EXIT_ERROR

    versions = read_versions(root / VERSIONS_FILE)
    print(f"verify-tools: comparing the machine against {root / VERSIONS_FILE}", flush=True)
    results: list[tuple[str, str, str]] = []
    for key, pin, command in tool_probes(versions):
        status, detail = check_tool(key, pin, command)
        results.append((key, status, detail))
    docker = docker_ready()
    for key in image_keys(versions):
        if docker is None:
            status, detail = SKIPPED, "Docker is not installed or the daemon is not running"
        else:
            status, detail = check_image(key, version(versions, key), docker)
        results.append((key, status, detail))

    counts = {MATCH: 0, MISMATCH: 0, SKIPPED: 0}
    for key, status, detail in results:
        counts[status] += 1
        print(f"{status:<8}  {key}: {detail}")
    print(
        f"verify-tools: {len(results)} key(s), {counts[MATCH]} match, {counts[MISMATCH]} mismatch, "
        f"{counts[SKIPPED]} skipped"
    )
    return EXIT_FAIL if counts[MISMATCH] else EXIT_PASS


if __name__ == "__main__":
    main_wrapper(main)
