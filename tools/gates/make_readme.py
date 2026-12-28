# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""Build make-readme: README.md, README.de.md and README.fr.md from the README TXT
variants (feat-4-v1-1-0-betterleaks-gate-documentation, REQ-004; decision D18).

The README content lives in one SpecMgr TXT per language; the build copies each variant
byte-identically -- frontmatter, body and Updates included, no transform -- so the
check-readme gate can compare bytes. The README TXT of a language is located by the stable
token `readme-source` in its do-not-edit HTML comment (the marker convention of phase 120;
_lib.readme_sources): exactly one file per language may carry it.

Contract: exit 0 when every variant file exists and was copied; exit 1 when a variant TXT
is missing or ambiguous (no marker file, or more than one -- the source cannot be resolved);
exit 2 when the recipe itself fails (a bad argument, an unwritable target). Exactly one
readme-source-marked file per language is expected under docs/txt/; the build reports the
missing variants and exits 1.

Usage: uv run --frozen python tools/gates/make_readme.py [--root DIR]
  --root: the repository to build (default: this repository; the tests use fixture trees).
"""

import shutil
from pathlib import Path

from _lib import (
    EXIT_ERROR,
    EXIT_FAIL,
    EXIT_PASS,
    REPO_ROOT,
    README_LANGUAGES,
    README_MARKER,
    GateError,
    main_wrapper,
    readme_sources,
)


def main(argv: list[str]) -> int:
    root = REPO_ROOT
    if argv[:1] == ["--root"] and len(argv) == 2:
        root = Path(argv[1]).resolve()
        if not root.is_dir():
            raise GateError(f"{root} is not a directory")
    elif argv:
        print("usage: make_readme.py [--root DIR]")
        return EXIT_ERROR

    sources = readme_sources(root)
    missing = False
    for lang, target in README_LANGUAGES.items():
        candidates = sources[lang]
        if len(candidates) != 1:
            print(
                f"FAIL  {lang}: {len(candidates)} README TXT candidates under docs/txt/{lang}/ "
                f"(expected exactly one file with the `{README_MARKER}` marker)"
            )
            missing = True
            continue
        source = candidates[0]
        destination = root / target
        try:
            shutil.copyfile(source, destination)
        except OSError as error:
            raise GateError(f"cannot copy {source} to {destination}: {error}") from error
        print(f"make-readme: {source.relative_to(root)} -> {target} (byte-identical copy)")
    if missing:
        print("make-readme: a variant TXT is missing or ambiguous; the READMEs were not fully built")
        return EXIT_FAIL
    print(f"make-readme: all {len(README_LANGUAGES)} READMEs built from their TXT variants")
    return EXIT_PASS


if __name__ == "__main__":
    main_wrapper(main)
