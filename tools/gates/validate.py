# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""Gate validate: every tracked specmgr document is valid (feat-1-ci-gate-standard, REQ-005).

Lints the tracked Markdown files under docs/ and .specmgr/ with `specmgr lint` in the
version SPECMGR_VERSION of tools/versions.env. Not checked: untracked and git-ignored
files; Markdown files that are not specmgr documents (`--skip-unrecognized` counts them
as skipped). A run that finds no document fails: a gate that checks nothing protects
nothing.

Usage: uv run --frozen python tools/gates/validate.py
"""

from _lib import EXIT_ERROR, REPO_ROOT, UTF8_ENV, git_files, main_wrapper, repo_versions, run, version

# git pathspecs: `*` also matches `/`, so `docs/*.md` is every Markdown file under docs/.
PATTERNS = ["docs/*.md", ".specmgr/*.md"]


def main(argv: list[str]) -> int:
    if argv:
        print("usage: validate.py", flush=True)
        return EXIT_ERROR
    specmgr = version(repo_versions(), "SPECMGR_VERSION")
    files = git_files(PATTERNS)
    if not files:
        print("validate: no tracked specmgr document found")
        return EXIT_ERROR
    print(f"validate: {len(files)} tracked Markdown files, specmgr {specmgr}", flush=True)
    command = ["uvx", "--quiet", "--from", f"biz-dfch-specmgr[mcp]=={specmgr}", "specmgr", "lint"]
    command.append("--skip-unrecognized")
    return run([*command, *files], cwd=REPO_ROOT, env=UTF8_ENV, shown=len(command))


if __name__ == "__main__":
    main_wrapper(main)
