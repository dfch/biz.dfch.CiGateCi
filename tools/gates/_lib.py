# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""Shared code of the gate scripts in tools/gates/ (feat-1-ci-gate-standard).

Do not run this file. The gate scripts import it; Python puts the folder of the started
script on sys.path, so `import _lib` works with `uv run --frozen python tools/gates/<x>.py`.

Exit codes of every gate script: 0 pass, 1 at least one finding, 2 the gate cannot decide
(a file is missing or wrong, a tool is missing).
"""

import os
import re
import shutil
import subprocess
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import yaml

# The root of the repository: tools/gates/_lib.py -> the folder two levels up.
REPO_ROOT = Path(__file__).resolve().parents[2]
VERSIONS_FILE = Path("tools") / "versions.env"

EXIT_PASS = 0
EXIT_FAIL = 1
EXIT_ERROR = 2

# The environment of a Python tool started with uvx (specmgr, zizmor, reuse): these tools
# print symbols that a Windows console code page cannot show. run() merges it with os.environ.
UTF8_ENV = {"PYTHONUTF8": "1"}


class GateError(Exception):
    """A file or a tool is missing or wrong, so the gate cannot decide (exit code 2)."""


def read_versions(path: Path) -> dict[str, str]:
    """Read a KEY=value env file: lines `KEY=value`, empty lines and comment lines (`#`).

    The file is the single source of the versions (tools/versions.env, tools/standard.env).
    A line in another form stops the gate, so that a typo cannot hide a version.
    """
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError as error:
        raise GateError(f"cannot read {path}: {error}") from error
    result: dict[str, str] = {}
    for number, line in enumerate(lines, start=1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        match = re.fullmatch(r"([A-Z][A-Z0-9_]*)=([^\s\"']+)", line)
        if not match:
            raise GateError(f"{path}, line {number}: the form is not KEY=value (no spaces, no quotes)")
        if match.group(1) in result:
            raise GateError(f"{path}, line {number}: {match.group(1)} is twice in the file")
        result[match.group(1)] = match.group(2)
    return result


def version(versions: dict[str, str], key: str) -> str:
    """Return one value of an env file, or stop the gate if the key is missing."""
    if key not in versions:
        raise GateError(f"{key} is not in the env file")
    return versions[key]


def repo_versions() -> dict[str, str]:
    """Read tools/versions.env of this repository."""
    return read_versions(REPO_ROOT / VERSIONS_FILE)


class UniqueKeyLoader(yaml.SafeLoader):
    """A YAML loader that stops for a key that is twice in one mapping.

    PyYAML keeps the last value of a key that is twice in a mapping; with this loader a
    second `run:` or `uses:` in a step cannot hide the first one.
    """

    def construct_mapping(self, node: yaml.MappingNode, deep: bool = False) -> dict[Any, Any]:
        keys: set[Any] = set()
        for key_node, _ in node.value:
            key = self.construct_object(key_node, deep=deep)
            if key in keys:
                raise yaml.constructor.ConstructorError(
                    None, None, f"the key {key!r} is twice in one mapping", key_node.start_mark
                )
            keys.add(key)
        return super().construct_mapping(node, deep)


def load_yaml(path: Path) -> Any:
    """Read one YAML document with UniqueKeyLoader.

    Invalid UTF-8 is an unreadable file like a missing one (the phase-160 hardening of
    tools/translation-languages.txt, extended to every YAML config of the standard -
    the review fix round of feat-6, decision D31): bytes that are not UTF-8 stop the
    gate (GateError, exit 2), they never escape as a traceback.
    """
    try:
        return yaml.load(path.read_text(encoding="utf-8"), Loader=UniqueKeyLoader)
    except (OSError, UnicodeDecodeError, yaml.YAMLError) as error:
        raise GateError(f"{path}: cannot read the YAML: {error}") from error


def workflow_files(root: Path) -> list[Path]:
    """Return the workflow files (*.yml, *.yaml) in <root>/.github/workflows/, sorted."""
    directory = root / ".github" / "workflows"
    if not directory.is_dir():
        return []
    return sorted([*directory.glob("*.yml"), *directory.glob("*.yaml")])


def action_files(root: Path) -> list[Path]:
    """Return the local actions <root>/.github/actions/*/action.y(a)ml, sorted."""
    directory = root / ".github" / "actions"
    if not directory.is_dir():
        return []
    return sorted([*directory.glob("*/action.yml"), *directory.glob("*/action.yaml")])


def git_files(patterns: Sequence[str], *, untracked: bool = False, cwd: Path = REPO_ROOT) -> list[str]:
    """Return the files that git knows for the pathspecs, relative to the root, sorted.

    With untracked=True the list also has the untracked files that .gitignore does not
    ignore, so that a local run checks a new file before its commit.
    """
    command = ["git", "ls-files", "-z", "--cached"]
    if untracked:
        command += ["--others", "--exclude-standard"]
    command += ["--", *patterns]
    try:
        output = subprocess.run(command, cwd=cwd, check=True, capture_output=True).stdout
    except (OSError, subprocess.CalledProcessError) as error:
        raise GateError(f"`{' '.join(command)}` failed: {error}") from error
    return sorted({name for name in output.decode("utf-8").split("\0") if name})


def docker_command() -> list[str]:
    """Return the command that starts Docker, or stop the gate if Docker is not usable."""
    docker = shutil.which("docker")
    if docker is None:
        raise GateError("Docker not found (the gate runs a pinned container)")
    probe = subprocess.run([docker, "info"], capture_output=True)
    if probe.returncode != 0:
        raise GateError("Docker is installed, but `docker info` fails (is the daemon running?)")
    return [docker]


def run(
    command: Sequence[str],
    *,
    cwd: Path = REPO_ROOT,
    env: dict[str, str] | None = None,
    unset: Sequence[str] = (),
    shown: int | None = None,
) -> int:
    """Run a command with the output on the console; return its exit code.

    The command is echoed first; with shown=N only its first N words (for a long file list).
    env: variables to set for the command only, on top of os.environ (for example UTF8_ENV).
    unset: variables of os.environ the command must NOT see (the sbom builder removes the
    venv selectors, so a tool that installs packages cannot touch the machine's environment).
    """
    words = list(command) if shown is None else [*command[:shown], f"<{len(command) - shown} more>"]
    print(f"+ {' '.join(words)}", flush=True)
    merged = dict(os.environ)
    if env:
        merged.update(env)
    for key in unset:
        merged.pop(key, None)
    try:
        return subprocess.run(list(command), cwd=cwd, env=merged).returncode
    except OSError as error:
        raise GateError(f"cannot start {command[0]}: {error}") from error


def main_wrapper(main: Any) -> None:
    """Run main(argv) and exit with its code; a GateError exits with 2."""
    try:
        code = main(sys.argv[1:])
    except GateError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        code = EXIT_ERROR
    sys.exit(code)


# feat-6-gate-improvement-1-2-0 (post-implementation review, decision D31): the Maven
# failure classification of the java-pack gates (the trio build/format/test and the
# coverage/mutation/property recipes that run ./mvnw). A non-zero Maven result is either
# a genuine check/test violation (a finding, exit 1) or an operational failure to run
# (dependency resolution, a plugin or glue execution error, a wrapper failure - GateError,
# exit 2, the house operational code). The classification captures the wrapper output and
# looks for markers (the contract is documented in the docstrings of the six gates):
#
#   * an operational marker wins: the run did not complete cleanly, so a violation reading
#     cannot be trusted (fail closed toward "the gate cannot decide");
#   * a violation marker (the caller passes the markers of its check) is a finding;
#   * a result with neither marker is operational: the gate cannot decide (an unknown
#     Maven wording never degrades to a misleading finding hint).
#
# The markers were verified 2026-12-29 against the real Maven Wrapper of this repository
# (Maven 3.9.12, wrapper 3.4.0, surefire 3.2.5, maven-compiler-plugin 3.13.0, spotless
# 2.44.5 with gjf 2.0.0 - decision D30) and against the PIT documentation for the PIT
# markers (the coverage minion cannot run on the JDKs of this machine; the markers come
# from the pitest.org quickstart, the "Mutation testing requires a green suite" contract).
MAVEN_OPERATIONAL_MARKERS: tuple[str, ...] = (
    # Dependency and plugin resolution (the run cannot build).
    "Could not resolve dependencies",
    "Could not find artifact",
    "Could not transfer artifact",
    "or one of its dependencies could not be resolved",
    "Non-resolvable parent POM",
    "repository system is offline",
    # Plugin and glue execution errors (the D30 NoSuchMethodError class).
    "NoSuchMethodError",
    "ClassNotFoundException",
    "NoClassDefFoundError",
    "AbstractMethodError",
    # Wrapper and JVM failures (the run cannot start Maven).
    "Could not find or load main class",
    "Failed to validate Maven wrapper SHA",
    "JAVA_HOME is not defined correctly",
    # Network failures of the dependency resolution.
    "UnknownHostException",
    "Connection refused",
    # PIT: the coverage minion crashed (the tool could not run, the tests are not red).
    "exited abnormally",
    "Pitest could not run any tests",
)


def run_mvnw(command: Sequence[str], *, cwd: Path, gate: str, violations: Sequence[str]) -> int:
    """Run the Maven Wrapper with the output captured; classify a non-zero result (decision D31).

    The classification contract of the java-pack gates: 0 the run is green (EXIT_PASS);
    1 a genuine check/test violation (EXIT_FAIL - a marker of `violations`, a regex each,
    is in the output); a GateError (exit 2) when the run failed to run: an operational
    marker of MAVEN_OPERATIONAL_MARKERS wins, and a result with no marker at all is
    operational too (the gate cannot decide; an unknown wording never becomes a finding).
    The captured output is echoed (the log is the evidence of the classification).
    """
    words = " ".join(command)
    print(f"+ {words}", flush=True)
    try:
        result = subprocess.run(list(command), cwd=cwd, capture_output=True, text=True)
    except OSError as error:
        raise GateError(f"cannot start {command[0]}: {error}") from error
    if result.returncode == EXIT_PASS:
        return EXIT_PASS
    output = f"{result.stdout or ''}{result.stderr or ''}"
    print(output, end="" if not output or output.endswith("\n") else "\n", flush=True)
    if any(marker in output for marker in MAVEN_OPERATIONAL_MARKERS):
        raise GateError(
            f"{gate}: `{' '.join(command)}` failed to run (exit code {result.returncode}): the output carries an "
            "operational marker (dependency resolution, a plugin or glue execution error, the wrapper); the gate "
            "cannot decide (the classification of decision D31)."
        )
    if any(re.search(pattern, output) for pattern in violations):
        return EXIT_FAIL
    raise GateError(
        f"{gate}: `{' '.join(command)}` failed to run (exit code {result.returncode}); the output carries no "
        "violation marker, so the failure is operational and the gate cannot decide (the classification of "
        "decision D31)."
    )


# feat-4-v1-1-0-betterleaks-gate-documentation (task 160.100, decision D21): the shared
# document enumeration of the two translation gates (check-translation-drift and
# check-translation-coverage), moved out of check_translations.py so both gates share one
# implementation and cannot drift apart. The shape follows the gate it was moved out of
# (phase 120): the git pathspecs, the id extraction, the document scan.

# The house layout of a document: docs/<type>/<lang>/<shard>/<file>.md. The git pathspec
# of one language: `*` also matches `/` (the validate.py pattern), so this is every
# Markdown file below docs/<...>/<lang>/, the shard directories included.
LANG_PATTERN = "docs/*/{lang}/*.md"

# The discovery pathspec: every Markdown file at least three levels below docs/ (`*` also
# matches `/`), so one git pass lists the language components of all of them.
DISCOVERY_PATTERN = "docs/*/*/*.md"

# The source language of every variant: EN is the source, never a variant.
SOURCE_LANGUAGE = "en"

# A language of the ISO-639-1 shape (two lowercase letters); a path component that is not
# of this shape is not a language and is filtered out of the discovery.
LANG_SHAPE = re.compile(r"[a-z]{2}")

UUID = r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"
FILE_ID = re.compile(rf"^({UUID})(?:-.*)?\.md$")
FRONTMATTER_ID = re.compile(rf"^id:\s*({UUID})\s*$", re.MULTILINE)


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


def languages(root: Path) -> list[str]:
    """Return the variant languages present under docs/, sorted: the language path components
    of the documents in ISO-639-1 shape, the source language excluded.

    One git pathspec pass (DISCOVERY_PATTERN); a component that is not of the ISO shape is
    not a language and is filtered out silently - the document scan warns about the paths
    it cannot use.
    """
    found: set[str] = set()
    for rel in git_files([DISCOVERY_PATTERN], untracked=True, cwd=root):
        parts = Path(rel).parts
        if len(parts) < 4 or parts[0] != "docs":
            continue
        lang = parts[2]
        if LANG_SHAPE.fullmatch(lang) and lang != SOURCE_LANGUAGE:
            found.add(lang)
    return sorted(found)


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


# feat-4-v1-1-0-betterleaks-gate-documentation (tasks 120.120/120.130, decision D18): the
# README mechanism. The README content lives in one SpecMgr TXT per language; the TXT of a
# language carries the stable token README_MARKER in its do-not-edit HTML comment, and
# make_readme.py and check_readme.py locate the source of each language with it (the
# orchestrator's marker convention of phase 120; phase 130 writes the TXTs).
# feat-6-gate-improvement-1-2-0 (task 160.120, decision D27): the marker is the
# COLON-TERMINATED token `readme-source:` - the form the three README TXT sources already
# carry - and not the bare word: prose that mentions the convention ("the readme-source
# marker") no longer matches, the ambiguity the third feat-4 review reported. The callers
# report the OFFENDING FILE PATHS on ambiguity (readme_source_report below).
README_MARKER = "readme-source:"

# The README languages and their generated files: byte-identical full copies of the TXT
# variants (frontmatter, body and Updates included; no transform, so check-readme compares
# bytes). The order is the build and check order.
README_LANGUAGES = {"en": "README.md", "de": "README.de.md", "fr": "README.fr.md"}


def readme_sources(root: Path) -> dict[str, list[Path]]:
    """Return the README TXT candidates per language: the files below docs/txt/<lang>/ whose
    text contains the README_MARKER token (the colon-terminated form, decision D27).

    The scan is a filesystem walk, not git: make-readme is a build step and builds what is
    on disk, tracked or not; the --root fixture trees of the tests need no git folder. A
    language with no candidate or with more than one is an error the callers report
    (make-readme: exit 1; check-readme: exit 2), naming the offending paths
    (readme_source_report).
    """
    result: dict[str, list[Path]] = {}
    for lang in README_LANGUAGES:
        directory = root / "docs" / "txt" / lang
        found: list[Path] = []
        for path in sorted(directory.rglob("*.md")):
            try:
                text = path.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            if README_MARKER in text:
                found.append(path)
        result[lang] = found
    return result


def readme_source_report(root: Path, lang: str, candidates: list[Path]) -> str:
    """Report the README TXT candidates of one language: the offending file paths when more
    than one matches (the ambiguity), the missing marker when none does (feat-6, task
    160.120). make-readme and check-readme share it, so the two cannot drift apart (the
    shared-code precedent of this module)."""
    directory = f"docs/txt/{lang}/"
    expected = f"(expected exactly one file with the `{README_MARKER}` marker)"
    if not candidates:
        return f"no README TXT candidate under {directory} {expected}"
    paths = ", ".join(str(path.relative_to(root)) for path in candidates)
    return f"{len(candidates)} README TXT candidates under {directory} {expected}: {paths}"


# feat-6-gate-improvement-1-2-0 (task 150.100, decision D26): the optional threshold of
# the per-pack coverage gates. The coverage gates are REPORT-FIRST (the plan, REQ-008: no
# threshold at adoption; the threshold is set from the measured baseline): a consuming
# repository that sets a threshold for a pack from its measured baseline writes the line
# `<pack> <percent>` into tools/coverage/thresholds.txt; a gate without a line for its
# pack makes the report and passes. The four coverage gates share this reader so the
# format cannot drift apart (the feat-4 shared-code precedent above).

COVERAGE_THRESHOLDS_FILE = Path("tools") / "coverage" / "thresholds.txt"

# The packs that carry a coverage gate (the packs of the standard).
COVERAGE_PACKS = ("python", "java", "js-ts", "dotnet")

THRESHOLD_LINE = re.compile(r"^(python|java|js-ts|dotnet) ([0-9]+(?:\.[0-9]+)?)$")


def coverage_threshold(root: Path, pack: str) -> float | None:
    """Return the line-coverage threshold (percent) of one pack, or None when no line sets it.

    The config file is optional (report-first: no threshold at adoption). A line that is
    not of the form `<pack> <percent>`, a percent outside 0..100 and a pack that is twice
    are config errors and stop the gate (fail closed, the house contract).
    """
    path = root / COVERAGE_THRESHOLDS_FILE
    if not path.is_file():
        return None
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError) as error:
        raise GateError(f"cannot read {path}: {error}") from error
    found: dict[str, float] = {}
    for number, raw in enumerate(lines, start=1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        match = THRESHOLD_LINE.fullmatch(line)
        if not match:
            raise GateError(
                f"{path}, line {number}: the line is not of the form `<pack> <percent>` "
                f"({'|'.join(COVERAGE_PACKS)} and a number between 0 and 100): {line}"
            )
        value = float(match.group(2))
        if not 0.0 <= value <= 100.0:
            raise GateError(f"{path}, line {number}: the percent {value} is not between 0 and 100")
        if match.group(1) in found:
            raise GateError(f"{path}, line {number}: {match.group(1)} is twice in the file")
        found[match.group(1)] = value
    return found.get(pack)
