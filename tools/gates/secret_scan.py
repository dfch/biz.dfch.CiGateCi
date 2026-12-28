# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""Gate secret-scan: no secret (token, key, password) in any commit of the git history
(feat-1-ci-gate-standard, REQ-005; feat-4-v1-1-0-betterleaks-gate-documentation, REQ-001).

betterleaks v2 scans every commit of the history (`betterleaks git`), in the pinned
container BETTERLEAKS_IMAGE of tools/versions.env, without network. Detection mode only:
--redact prints the findings redacted and --exit-code 1 exits non-zero on a finding;
-v/--validate and -a/--analyze would check the credentials against provider APIs and are
never used. This repository runs no scanner config, so the embedded default rules apply.
Git-ignored files are never in the history and are not scanned. CI must check out the
full history (`fetch-depth: 0`).

The repository is mounted read-only. In a git worktree, .git is a file that points to
the git folder of the main clone; that folder is mounted at the same path, so git in
the container finds it. Git in the container belongs to another user than the files, so
the repository is marked as a safe directory.

Usage: uv run --frozen python tools/gates/secret_scan.py [--root DIR]
  --root: the repository to scan (default: this repository; the tests use scratch repos).
"""

import subprocess
from pathlib import Path

from _lib import EXIT_ERROR, REPO_ROOT, GateError, docker_command, main_wrapper, repo_versions, run, version


def git_common_dir(root: Path) -> Path:
    """Return the git folder that holds the objects (the main clone's .git for a worktree)."""
    try:
        output = subprocess.run(
            ["git", "rev-parse", "--path-format=absolute", "--git-common-dir"],
            cwd=root,
            check=True,
            capture_output=True,
            text=True,
        ).stdout
    except (OSError, subprocess.CalledProcessError) as error:
        raise GateError(f"cannot find the git folder: {error}") from error
    return Path(output.strip())


def main(argv: list[str]) -> int:
    root = REPO_ROOT
    if argv[:1] == ["--root"] and len(argv) == 2:
        root = Path(argv[1]).resolve()
        if not root.is_dir():
            raise GateError(f"{root} is not a directory")
    elif argv:
        print("usage: secret_scan.py [--root DIR]")
        return EXIT_ERROR
    image = version(repo_versions(), "BETTERLEAKS_IMAGE")
    docker = docker_command()
    mounts = ["-v", f"{root}:{root}:ro"]
    common = git_common_dir(root)
    if not common.is_relative_to(root):
        mounts += ["-v", f"{common}:{common}:ro"]
    command = [
        *docker,
        "run",
        "--rm",
        "--network",
        "none",
        *mounts,
        "-e",
        "GIT_CONFIG_COUNT=1",
        "-e",
        "GIT_CONFIG_KEY_0=safe.directory",
        "-e",
        "GIT_CONFIG_VALUE_0=*",
        image,
        "git",
        str(root),
        "--no-banner",
        "--redact",
        "--exit-code",
        "1",
    ]
    return run(command)


if __name__ == "__main__":
    main_wrapper(main)
