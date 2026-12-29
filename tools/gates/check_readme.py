# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""Gate check-readme: the generated READMEs byte-match their README TXT variants
(feat-4-v1-1-0-betterleaks-gate-documentation, REQ-004; decision D18).

The README content lives in one SpecMgr TXT per language; make-readme copies each variant
byte-identically to README.md (en), README.de.md (de) and README.fr.md (fr). This gate
compares the bytes of every copy with its source: a generated README that differs from its
TXT (or is missing) breaks the rule "the README equals the document minus nothing" that the
byte-identical build rests on.

The README TXT of a language is located by the stable token `readme-source:` in its
do-not-edit HTML comment (the marker convention of phase 120, made specific in feat-6
phase 160 - decision D27; _lib.readme_sources): exactly one file per language may carry
it.

Contract: exit 0 when all three READMEs byte-match their variants; exit 1 on a mismatch or
a missing copy; exit 2 when a source TXT cannot be read (no marker file or more than one --
an ambiguous source cannot be compared -- or an unreadable file; the report names the
offending file paths). Exactly one readme-source:-marked file per language is expected
under docs/txt/; a missing or ambiguous source is reported and the gate exits 2.

Usage: uv run --frozen python tools/gates/check_readme.py [--root DIR]
  --root: the repository to check (default: this repository; the tests use fixture trees).
"""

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
    readme_source_report,
    readme_sources,
)


def main(argv: list[str]) -> int:
    root = REPO_ROOT
    if argv[:1] == ["--root"] and len(argv) == 2:
        root = Path(argv[1]).resolve()
        if not root.is_dir():
            raise GateError(f"{root} is not a directory")
    elif argv:
        print("usage: check_readme.py [--root DIR]")
        return EXIT_ERROR

    sources = readme_sources(root)
    mismatches = 0
    unreadable = False
    for lang, target in README_LANGUAGES.items():
        candidates = sources[lang]
        if len(candidates) != 1:
            print(f"FAIL  {lang}: the source TXT cannot be read: {readme_source_report(root, lang, candidates)}")
            unreadable = True
            continue
        source = candidates[0]
        destination = root / target
        if not destination.is_file():
            print(f"FAIL  {target}: the generated copy is missing (build it with `just make-readme`)")
            mismatches += 1
            continue
        try:
            identical = destination.read_bytes() == source.read_bytes()
        except OSError as error:
            raise GateError(f"cannot read {destination}: {error}") from error
        if identical:
            print(f"ok    {target}: byte-identical to {source.relative_to(root)}")
        else:
            print(f"FAIL  {target}: differs from {source.relative_to(root)} (rebuild with `just make-readme`)")
            mismatches += 1
    if unreadable:
        print(
            "check-readme: a source TXT is missing or ambiguous "
            f"(expected exactly one file with the `{README_MARKER}` marker per language under docs/txt/)"
        )
        return EXIT_ERROR
    if mismatches:
        print(f"check-readme: {mismatches} README(s) do not match their variant")
        return EXIT_FAIL
    print(f"check-readme: all {len(README_LANGUAGES)} READMEs byte-match their TXT variants")
    return EXIT_PASS


if __name__ == "__main__":
    main_wrapper(main)
