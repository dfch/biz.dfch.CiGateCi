# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""Gate check-translation-coverage: every EN document has a variant in every mandated
language, and no orphan variant exists (feat-4-v1-1-0-betterleaks-gate-documentation,
REQ-009; decisions D19, D21).

The mandated set is the repository configuration tools/translation-languages.txt: one
ISO-639-1 code per line, blank lines and `#` comment lines ignored, the SPDX header like
tools/versions.env; the file is the repository's configuration, not manifest-covered -
the same status as versions.env. A missing or unreadable config (a read failure or
invalid UTF-8 - a UnicodeDecodeError is an unreadable file, the coverage_threshold
precedent of _lib.py), a line that is neither blank, comment nor `[a-z]{2}` (an inline
comment included - the read_versions precedent, a typo cannot hide a language), a code
twice in the file, a line that mandates the source language 'en' (a mandated EN variant
is nonsensical - EN is the source, never a variant), or an empty set is a GateError
(exit 2): a gate that checks nothing protects nothing.

The gate enumerates the EN documents and the variants of EVERY discovered language (the
shared _lib enumeration, the same as check-translation-drift; pure git enumeration, no
specmgr and no tool process of any kind) and reports:

- a WARN when an EN document lacks a variant in a mandated language (the missing-variant
  check; a mandated language without documents warns for every EN document);
- a WARN on an orphan variant (a variant whose (type, id) has no EN source) in ANY
  language - the enumeration covers every language for orphan detection, the mandated set
  only drives the missing-variant check.

A duplicate EN document or variant is a WARN too (the first one wins), as in the drift
gate. Exit 0 in WARN mode (the default; the CI job runs the plain recipe, check-workflows
forbids arguments); --strict exits 1 on any finding. An operational failure exits 2: the
config is missing or wrong, or no EN document exists under docs/.

Usage: uv run --frozen python tools/gates/check_translation_coverage.py [--root DIR] [--strict]
  --root: the repository to check (default: this repository; the tests use fixture trees).
  --strict: exit 1 on any finding instead of warning.
"""

import re
from pathlib import Path

from _lib import (
    EXIT_ERROR,
    EXIT_FAIL,
    EXIT_PASS,
    REPO_ROOT,
    SOURCE_LANGUAGE,
    GateError,
    languages,
    main_wrapper,
    scan,
)

# The mandated set: the repository's configuration, not manifest-covered (the same status
# as versions.env; decision D21).
CONFIG_FILE = Path("tools") / "translation-languages.txt"

# One language line of the config: an ISO-639-1-shaped lowercase two-letter code.
LANG_LINE = re.compile(r"[a-z]{2}")


def mandated_languages(root: Path) -> list[str]:
    """Return the mandated variant languages of <root>/tools/translation-languages.txt, in
    file order: one ISO-639-1 code per line, blank lines and `#` comment lines (the SPDX
    header included) ignored. A missing or unreadable file (a read failure or invalid
    UTF-8), a line that is neither blank, comment nor `[a-z]{2}`, a code twice in the
    file, a line that mandates the source language 'en', or an empty set is a GateError -
    the config is the single source of the mandated set, a typo cannot hide a language
    (the read_versions precedent) and a mandated EN variant is nonsensical (feat-6,
    task 160.130)."""
    path = root / CONFIG_FILE
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError) as error:
        raise GateError(f"cannot read {path}: {error}") from error
    result: list[str] = []
    for number, line in enumerate(lines, start=1):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if not LANG_LINE.fullmatch(stripped):
            raise GateError(f"{path}, line {number}: the form is not an ISO-639-1 code ([a-z]{{2}}): {line!r}")
        if stripped == SOURCE_LANGUAGE:
            raise GateError(
                f"{path}, line {number}: the source language '{SOURCE_LANGUAGE}' cannot be a mandated "
                f"variant language (EN is the source, never a variant)"
            )
        if stripped in result:
            raise GateError(f"{path}, line {number}: {stripped} is twice in the file")
        result.append(stripped)
    if not result:
        raise GateError(f"{path} mandates no language: a gate that checks nothing protects nothing")
    return result


def main(argv: list[str]) -> int:
    root = REPO_ROOT
    strict = False
    index = 0
    while index < len(argv):
        argument = argv[index]
        if argument == "--root" and index + 1 < len(argv):
            root = Path(argv[index + 1]).resolve()
            if not root.is_dir():
                raise GateError(f"{root} is not a directory")
            index += 2
        elif argument == "--strict":
            strict = True
            index += 1
        else:
            print("usage: check_translation_coverage.py [--root DIR] [--strict]")
            return EXIT_ERROR

    mandated = mandated_languages(root)
    warnings: list[str] = []
    en_documents = scan(root, SOURCE_LANGUAGE, warnings)
    if not en_documents:
        raise GateError(f"no EN document under docs/ of {root}: a gate that checks nothing protects nothing")
    langs = languages(root)
    variant_documents = {lang: scan(root, lang, warnings) for lang in langs}

    # The unique EN documents by (type, id); a duplicate is a WARN, the first one wins.
    en_by_id: dict[tuple[str, str], str] = {}
    for kind, doc_id, rel in en_documents:
        if (kind, doc_id) in en_by_id:
            warnings.append(f"WARN  {rel}: duplicate EN document for {kind} {doc_id}; the first one wins")
            continue
        en_by_id[(kind, doc_id)] = rel

    # The variants per language: the orphan check covers every discovered language (a
    # variant whose (type, id) has no EN source); a duplicate is a WARN, the first wins.
    variant_ids: dict[str, set[tuple[str, str]]] = {lang: set() for lang in langs}
    for lang in langs:
        for kind, doc_id, rel in variant_documents[lang]:
            if (kind, doc_id) in variant_ids[lang]:
                warnings.append(f"WARN  {rel}: duplicate {lang} variant for {kind} {doc_id}; the first one wins")
                continue
            variant_ids[lang].add((kind, doc_id))
            if (kind, doc_id) not in en_by_id:
                warnings.append(f"WARN  {rel}: orphan {lang} variant; no EN source to compare it with")

    # The missing-variant check: every EN document needs a variant in every mandated
    # language; a mandated language without documents warns for every EN document.
    for kind, doc_id in sorted(en_by_id):
        for lang in mandated:
            if (kind, doc_id) not in variant_ids.get(lang, set()):
                warnings.append(f"WARN  {kind} {doc_id}: no {lang} variant of {en_by_id[(kind, doc_id)]}")

    variants = sum(len(ids) for ids in variant_ids.values())
    mode = "--strict: any finding exits 1" if strict else "WARN mode: findings do not fail the gate (decision D19)"
    for line in warnings:
        print(line)
    print(
        f"check-translation-coverage: {len(en_by_id)} EN document(s), {len(mandated)} mandated language(s) "
        f"({', '.join(mandated)}), {variants} variant(s), {len(warnings)} finding(s); {mode}"
    )
    return EXIT_FAIL if strict and warnings else EXIT_PASS


if __name__ == "__main__":
    main_wrapper(main)
