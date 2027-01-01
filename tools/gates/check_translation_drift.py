# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""Gate check-translation-drift: the document variants have no drift and no staleness
(feat-4-v1-1-0-betterleaks-gate-documentation, REQ-006; decisions D19, D21).

The gate discovers the variant languages under docs/ dynamically (the shared _lib
enumeration: the language path components in ISO-639-1 shape, the source language
excluded), enumerates the EN documents and the variants of every discovered language, and
calls the specmgr tool check_translation_drift for every complete (type, id, language)
pair -- all pairs in a single uvx process (the validate.py pattern; SPECMGR_VERSION is
read from tools/versions.env at runtime, never hardcoded). A pair with a hole (an EN
document without a variant, a variant without an EN source) is skipped silently:
existence is the coverage gate's job (check-translation-coverage, REQ-009). A language
the pinned specmgr has no heading table for is an informational skip: the snippet probes
the heading table (resolve_heading_table, per language, cached) before the tool call and
the gate prints an INFO line; the skip never counts toward --strict. The probe catches
ValueError only - the exception the pinned specmgr (0.42.0, verified 2026-12-31) raises
for a language it has no heading table for; any other exception (an internal resolver or
packaging failure) propagates, the uvx process fails and the gate exits 2: an operational
failure is never an informational skip (feat-6, task 160.140). A per-pair error of the
drift TOOL stays a WARN finding (the catch around the tool call is broad by design).

Root resolution: the drift tool resolves the documents under the environment variable
SPECMGR_DOCS_DIR of the specmgr configuration (default: `docs` below the current working
directory); the gate sets it to <root>/docs of the tree it checks, so the --root DIR seam
(the check_standard.py / secret_scan.py pattern) points the whole check at another tree.

A finding is a WARN line: structural drift (missing, extra, reordered or unparseable
sections), staleness (the EN `updated` newer than the variant's) and a per-pair error of
the drift tool. Exit 0 in WARN mode (the default; the CI job runs the plain recipe,
check-workflows forbids arguments); --strict exits 1 on any finding. An operational
failure exits 2: the pinned specmgr cannot run, versions.env is unreadable, or no EN
document exists under docs/ -- a gate that checks nothing protects nothing.

Usage: uv run --frozen python tools/gates/check_translation_drift.py [--root DIR] [--strict]
  --root: the repository to check (default: this repository; the tests use fixture trees).
  --strict: exit 1 on any finding instead of warning.
"""

import json
import os
import subprocess
from pathlib import Path
from typing import Any

from _lib import (
    EXIT_ERROR,
    EXIT_FAIL,
    EXIT_PASS,
    REPO_ROOT,
    SOURCE_LANGUAGE,
    UTF8_ENV,
    GateError,
    languages,
    main_wrapper,
    repo_versions,
    scan,
    version,
)

# The snippet the uvx process runs: it reads the pair list from stdin, probes the heading
# table of every language once (a language the pinned specmgr has no heading table for is
# an informational skip - a "skipped" entry, never a tool call; the probe catches ValueError
# only, the verified no-table exception - any other exception propagates and fails the
# check), calls the drift tool for every supported pair and prints one JSON object per pair
# on stdout (the result, the skip reason, or the error the tool raised). One uvx invocation
# checks all pairs in a single process (REQ-006). The pair list is data on stdin, so no
# quoting can corrupt it; the snippet itself is fixed text.
DRIFT_SNIPPET = """
import json
import sys

from biz.dfch.specmgr.general.models.heading_table import resolve_heading_table
from biz.dfch.specmgr.general.tools.check_translation_drift import check_translation_drift

pairs = json.load(sys.stdin)
supported = {}
results = []
for pair in pairs:
    language = pair["language"]
    entry = {"type": pair["type"], "id": pair["id"], "language": language}
    if language not in supported:
        try:
            resolve_heading_table(language)
        except ValueError as error:
            # The only skip: the pinned specmgr has no heading table for the language.
            # Any other exception propagates (the uvx process fails, the gate exits 2) -
            # an internal resolver or packaging failure is an operational failure, never
            # an informational skip (feat-6, task 160.140).
            supported[language] = f"{type(error).__name__}: {error}"
        else:
            supported[language] = ""
    if supported[language]:
        entry["skipped"] = supported[language]
    else:
        try:
            drift = check_translation_drift(type=pair["type"], id=pair["id"], language=language)
            entry["result"] = drift.model_dump(mode="json")
        except Exception as error:
            entry["error"] = f"{type(error).__name__}: {error}"
    results.append(entry)
print(json.dumps(results))
"""


def drift_findings(results: list[dict[str, Any]]) -> tuple[list[str], list[str], int]:
    """Turn the drift results of the uvx process into lines and return (WARN lines, INFO
    lines, skipped pairs): the WARN lines are the findings (structural drift, staleness, a
    per-pair error of the drift tool); the INFO lines are the informational skips, one per
    unsupported language - they never count toward --strict."""
    warnings: list[str] = []
    skipped: dict[str, str] = {}
    skipped_pairs = 0
    for entry in results:
        where = f"{entry['type']} {entry['id']} ({entry['language']})"
        if "skipped" in entry:
            skipped.setdefault(entry["language"], entry["skipped"])
            skipped_pairs += 1
            continue
        if "error" in entry:
            warnings.append(f"WARN  {where}: the drift tool raised: {entry['error']}")
            continue
        result = entry["result"]
        for finding in result["structural"]:
            warnings.append(f"WARN  {where}: {finding['kind']}: {finding['message']}")
        if result["stale"]:
            warnings.append(
                f"WARN  {where}: stale: the source was updated {result['source_updated']} "
                f"after the variant {result['variant_updated']}"
            )
        if result["staleness_error"]:
            warnings.append(f"WARN  {where}: staleness not comparable: {result['staleness_error']}")
    infos = [
        f"INFO  language {lang}: the pinned specmgr has no heading table; the pairs of this language are "
        f"skipped ({reason})"
        for lang, reason in sorted(skipped.items())
    ]
    return warnings, infos, skipped_pairs


def run_drift_check(root: Path, specmgr: str, pairs: list[tuple[str, str, str]]) -> tuple[list[str], list[str], int]:
    """Run the one uvx invocation for all pairs; return (WARN lines, INFO lines, skipped pairs)."""
    payload = json.dumps([{"type": kind, "id": doc_id, "language": lang} for kind, doc_id, lang in pairs])
    command = ["uvx", "--quiet", "--from", f"biz-dfch-specmgr[mcp]=={specmgr}", "python", "-c", DRIFT_SNIPPET]
    environment = {**os.environ, **UTF8_ENV, "SPECMGR_DOCS_DIR": str(root / "docs")}
    print(f"check-translation-drift: {len(pairs)} pair(s) in one uvx process (specmgr {specmgr})", flush=True)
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
            print("usage: check_translation_drift.py [--root DIR] [--strict]")
            return EXIT_ERROR

    specmgr = version(repo_versions(), "SPECMGR_VERSION")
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

    # The variants by language and (type, id); a duplicate is a WARN, the first one wins.
    # An orphan (a variant without an EN source) is not a drift pair and is never sent to
    # the tool - it is a finding of the coverage gate (REQ-009), so this gate stays silent.
    variant_ids: dict[str, set[tuple[str, str]]] = {lang: set() for lang in langs}
    for lang in langs:
        for kind, doc_id, rel in variant_documents[lang]:
            if (kind, doc_id) in variant_ids[lang]:
                warnings.append(f"WARN  {rel}: duplicate {lang} variant for {kind} {doc_id}; the first one wins")
                continue
            variant_ids[lang].add((kind, doc_id))

    # The complete pairs: an EN document and its variant of the language. A hole (a missing
    # variant, an orphan variant) is skipped silently - REQ-006/REQ-009, decision D21.
    pairs: list[tuple[str, str, str]] = []
    for kind, doc_id in sorted(en_by_id):
        for lang in langs:
            if (kind, doc_id) in variant_ids[lang]:
                pairs.append((kind, doc_id, lang))

    if pairs:
        tool_warnings, infos, skipped = run_drift_check(root, specmgr, pairs)
    else:
        tool_warnings, infos, skipped = [], [], 0
    findings = warnings + tool_warnings
    for line in infos:
        print(line)
    for line in findings:
        print(line)
    checked = len(pairs) - skipped
    mode = "--strict: any finding exits 1" if strict else "WARN mode: findings do not fail the gate (decision D19)"
    print(
        f"check-translation-drift: {len(en_by_id)} EN document(s), {len(langs)} language(s) discovered, "
        f"{checked} pair(s) checked, {len(findings)} finding(s), {skipped} informational skip(s); {mode}"
    )
    return EXIT_FAIL if strict and findings else EXIT_PASS


if __name__ == "__main__":
    main_wrapper(main)
