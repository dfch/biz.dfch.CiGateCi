# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""Gate check-sudo: no script of the project runs a command with sudo (feat-1, REQ-005).

A gate or a recipe must work with the rights of the user, locally and in CI.

Without arguments the gate checks the files in tools/, .github/, .specmgr/feat/*/bin/ and
the justfile: the tracked files and the untracked files that .gitignore does not ignore (so
a local run checks a new script before its commit). Not checked: the gate-test examples in
tools/gates/fixtures/ and tests/fixtures/ (they use sudo on purpose) and this file, which
names the command. With arguments: only the given files (the tests use this).

A finding is the word `sudo` at the start of a command (at the start of the line or after
`;`, `&`, `|`, `(`, a backtick or a space) on a line that is not a comment line (`#`).

Usage: uv run --frozen python tools/gates/check_sudo.py [file ...]
"""

import re
from pathlib import Path

from _lib import EXIT_FAIL, EXIT_PASS, REPO_ROOT, git_files, main_wrapper

PATHSPECS = [
    "tools",
    ".github",
    ".specmgr/feat/*/bin/*",
    "justfile",
    ":(exclude)tools/gates/fixtures/*",
    ":(exclude)tests/fixtures/*",
]
SELF = "tools/gates/check_sudo.py"
SUDO = re.compile(r"(^|[;&|(`\s])sudo(\s|$)")
COMMENT = re.compile(r"^\s*#")


def findings(path: Path) -> list[int]:
    """Return the numbers of the lines of a file that run sudo."""
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return []  # a binary file runs no command
    return [
        number
        for number, line in enumerate(text.splitlines(), start=1)
        if SUDO.search(line) and not COMMENT.match(line)
    ]


def main(argv: list[str]) -> int:
    if argv:
        files = [Path(name) for name in argv]
    else:
        files = [REPO_ROOT / name for name in git_files(PATHSPECS, untracked=True) if name != SELF]
    checked = 0
    failed = 0
    for path in files:
        if not path.is_file():
            continue
        checked += 1
        lines = findings(path)
        for number in lines:
            print(f"sudo: {path}:{number}")
        failed += bool(lines)
    print(f"checked: {checked} files, failed: {failed}")
    return EXIT_FAIL if failed else EXIT_PASS


if __name__ == "__main__":
    main_wrapper(main)
