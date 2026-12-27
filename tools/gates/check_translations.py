# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""Gate check-translations: the de/fr variants of every document have no drift
(feat-4-v1-1-0-betterleaks-gate-documentation, REQ-006; decision D19).

The gate enumerates the documents under docs/*/en/ and their de/fr variants (git pathspecs
via _lib.git_files, tracked and not-yet-committed files alike), then calls the specmgr tool
check_translation_drift for every (type, id, language) pair -- all pairs in a single uvx
process (the validate.py pattern; SPECMGR_VERSION is read from tools/versions.env at
runtime, never hardcoded). The drift tool raises a not-found error when a side is absent,
so the gate's own enumeration reports the missing variants (and orphan variants without an
EN source) as coverage WARNs without calling the tool for them.

Root resolution: the drift tool resolves the documents under the environment variable
SPECMGR_DOCS_DIR of the specmgr configuration (default: `docs` below the current working
directory); the gate sets it to <root>/docs of the tree it checks, so the --root DIR seam
(the check_standard.py / secret_scan.py pattern) points the whole check at another tree.

A finding is a WARN line: structural drift (missing, extra, reordered or unparseable
sections) and staleness (the EN `updated` newer than the variant's). Exit 0 in WARN mode
(the default; the CI job runs the plain recipe, check-workflows forbids arguments);
--strict exits 1 on any finding. An operational failure (the pinned specmgr cannot run,
versions.env unreadable) exits 2.

Usage: uv run --frozen python tools/gates/check_translations.py [--root DIR] [--strict]
  --root: the repository to check (default: this repository; the tests use fixture trees).
  --strict: exit 1 on any finding instead of warning.
"""

import json
import os
import re
import subprocess
from pathlib import Path
from typing import Any

from _lib import (
    EXIT_ERROR,
    EXIT_FAIL,
    EXIT_PASS,
    REPO_ROOT,
    UTF8_ENV,
    GateError,
    git_files,
    main_wrapper,
    repo_versions,
    version,
)

# The languages the standard translates to (REQ-005); EN is the source, never a variant.
VARIANT_LANGUAGES = ("de", "fr")

# The git pathspec of one language: `*` also matches `/` (the validate.py pattern), so this
# is every Markdown file below docs/<...>/<lang>/, the shard directories included.
LANG_PATTERN = "docs/*/{lang}/*.md"

UUID = r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"
FILE_ID = re.compile(rf"^({UUID})(?:-.*)?\.md$")
FRONTMATTER_ID = re.compile(rf"^id:\s*({UUID})\s*$", re.MULTILINE)

# The snippet the uvx process runs: it reads the pair list from stdin, calls the drift tool
# for every pair and prints one JSON object per pair on stdout (the result, or the error the
# tool raised). One uvx invocation checks all pairs in a single process (REQ-006). The pair
# list is data on stdin, so no quoting can corrupt it; the snippet itself is fixed text.
DRIFT_SNIPPET = """
import json
import sys

from biz.dfch.specmgr.general.tools.check_translation_drift import check_translation_drift

pairs = json.load(sys.stdin)
results = []
for pair in pairs:
    entry = {"type": pair["type"], "id": pair["id"], "language": pair["language"]}
    try:
        drift = check_translation_drift(type=pair["type"], id=pair["id"], language=pair["language"])
        entry["result"] = drift.model_dump(mode="json")
    except Exception as error:
        entry["error"] = f"{type(error).__name__}: {error}"
    results.append(entry)
print(json.dumps(results))
"""


def document_id(root: Path, rel: str) -> str | None:
    """Return the id of a document: from its file name (`<id>-<slug>.md`), else its frontmatter."""
    match = FILE_ID.match(Path(rel).name)
    if match:
        return match.group(1)
    try:
        head = (root / rel).read_text(encoding="utf-8", errors="replace")[:4096]
    except OSError:
        return None
    match = FRONTMATTER_ID.search(head)
    return match.group(1) if match else None


def scan(root: Path, lang: str, warnings: list[str]) -> list[tuple[str, str, str]]:
    """Return the (type, id, path) of every document of one language below docs/; warn on the rest."""
    result: list[tuple[str, str, str]] = []
    for rel in git_files([LANG_PATTERN.format(lang=lang)], untracked=True, cwd=root):
        parts = Path(rel).parts
        if len(parts) != 5 or parts[0] != "docs" or parts[2] != lang:
            warnings.append(f"WARN  {rel}: unexpected document path (expected docs/<type>/{lang}/<shard>/<file>)")
            continue
        doc_id = document_id(root, rel)
        if doc_id is None:
            warnings.append(f"WARN  {rel}: no id in the file name or the frontmatter; the pair is not checked")
            continue
        result.append((parts[1], doc_id, rel))
    return result


def drift_findings(results: list[dict[str, Any]]) -> list[str]:
    """Turn the drift results of the uvx process into WARN lines (structural drift, staleness)."""
    lines: list[str] = []
    for entry in results:
        where = f"{entry['type']} {entry['id']} ({entry['language']})"
        if "error" in entry:
            lines.append(f"WARN  {where}: the drift tool raised: {entry['error']}")
            continue
        result = entry["result"]
        for finding in result["structural"]:
            lines.append(f"WARN  {where}: {finding['kind']}: {finding['message']}")
        if result["stale"]:
            lines.append(
                f"WARN  {where}: stale: the source was updated {result['source_updated']} "
                f"after the variant {result['variant_updated']}"
            )
        if result["staleness_error"]:
            lines.append(f"WARN  {where}: staleness not comparable: {result['staleness_error']}")
    return lines


def run_drift_check(root: Path, specmgr: str, pairs: list[tuple[str, str, str]]) -> list[str]:
    """Run the one uvx invocation for all pairs; return its WARN lines."""
    payload = json.dumps([{"type": kind, "id": doc_id, "language": lang} for kind, doc_id, lang in pairs])
    command = ["uvx", "--quiet", "--from", f"biz-dfch-specmgr[mcp]=={specmgr}", "python", "-c", DRIFT_SNIPPET]
    environment = {**os.environ, **UTF8_ENV, "SPECMGR_DOCS_DIR": str(root / "docs")}
    print(f"check-translations: {len(pairs)} pair(s) in one uvx process (specmgr {specmgr})", flush=True)
    try:
        completed = subprocess.run(command, input=payload, capture_output=True, text=True, cwd=root, env=environment)
    except OSError as error:
        raise GateError(f"cannot start uvx: {error}") from error
    if completed.returncode != 0:
        tail = "\n".join(completed.stderr.splitlines()[-5:])
        raise GateError(f"the uvx drift check failed (exit {completed.returncode}): {tail}")
    try:
        results = json.loads(completed.stdout)
    except ValueError as error:
        raise GateError(f"the uvx drift check printed no JSON: {error}") from error
    return drift_findings(results)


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
            print("usage: check_translations.py [--root DIR] [--strict]")
            return EXIT_ERROR

    specmgr = version(repo_versions(), "SPECMGR_VERSION")
    warnings: list[str] = []
    en_documents = scan(root, "en", warnings)
    variant_documents = {lang: scan(root, lang, warnings) for lang in VARIANT_LANGUAGES}

    en_by_id: dict[tuple[str, str], str] = {}
    for kind, doc_id, rel in en_documents:
        if (kind, doc_id) in en_by_id:
            warnings.append(f"WARN  {rel}: duplicate EN document for {kind} {doc_id}; the first one wins")
            continue
        en_by_id[(kind, doc_id)] = rel

    # The coverage findings of the enumeration: a missing variant and an orphan variant are
    # not drift pairs (the drift tool raises not-found for them), so the tool is never called
    # for a pair with a hole.
    variant_ids: dict[str, set[tuple[str, str]]] = {lang: set() for lang in VARIANT_LANGUAGES}
    for lang in VARIANT_LANGUAGES:
        for kind, doc_id, rel in variant_documents[lang]:
            if (kind, doc_id) in variant_ids[lang]:
                warnings.append(f"WARN  {rel}: duplicate {lang} variant for {kind} {doc_id}; the first one wins")
                continue
            variant_ids[lang].add((kind, doc_id))
            if (kind, doc_id) not in en_by_id:
                warnings.append(f"WARN  {rel}: orphan {lang} variant; no EN source to compare it with")
    pairs: list[tuple[str, str, str]] = []
    for kind, doc_id in sorted(en_by_id):
        for lang in VARIANT_LANGUAGES:
            if (kind, doc_id) in variant_ids[lang]:
                pairs.append((kind, doc_id, lang))
            else:
                warnings.append(f"WARN  {kind} {doc_id}: no {lang} variant of {en_by_id[(kind, doc_id)]}")

    findings = warnings + (run_drift_check(root, specmgr, pairs) if pairs else [])
    for line in findings:
        print(line)
    variants = sum(len(ids) for ids in variant_ids.values())
    mode = "--strict: any finding exits 1" if strict else "WARN mode: findings do not fail the gate (decision D19)"
    print(
        f"check-translations: {len(en_by_id)} EN document(s), {variants} variant(s), "
        f"{len(pairs)} pair(s) checked, {len(findings)} finding(s); {mode}"
    )
    return EXIT_FAIL if strict and findings else EXIT_PASS


if __name__ == "__main__":
    main_wrapper(main)
