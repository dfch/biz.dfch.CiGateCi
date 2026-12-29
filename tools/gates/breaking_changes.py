# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""Gate breaking-changes: the breaking changes of the OpenAPI contract, with oasdiff
(feat-6-gate-improvement-1-2-0, task 150.120; REQ-008; the SpecMgrDemo model,
tools/gates/breaking_changes.py there, decision D26).

The gate runs ONLY where a consuming repository carries a contract (the plan: "only for
a consuming repository that carries a contract"): a repository without a contract passes
vacuously with an informational line (this repository carries none - the gate passes
here vacuously, the dead-code "no language" pattern).

What the gate does:

  1. It resolves the base of the comparison: --base, else $GITHUB_BASE_REF of a pull
     request (the base branch of the pull request: a pull request to dev compares with
     dev, a release pull request to main with main - the SpecMgrDemo justfile model),
     else origin/dev.
  2. It finds the merge base of the base and HEAD (`git merge-base`); a base that does
     not exist or has no merge base with HEAD stops the gate (exit 2; the CI job checks
     out with fetch-depth: 0, like commit-check).
  3. It looks for the contract (--contract, else contracts/openapi.yaml) at the merge
     base and in the WORKING TREE (decision D31, review fix E4: the local run compares the
     contract the developer carries; in CI the working tree is the checkout of the pull
     request head - the gate never reads a commit object of HEAD):
        - neither has it: the repository carries no contract; the gate passes with an
          informational line (the vacuous pass);
        - the base has none and the working tree has one: the pull request adds the
          contract; there is nothing to compare, the gate passes (the SpecMgrDemo rule);
        - the base has one and the working tree does not: a deleted contract is a breaking
          change of the whole interface; the gate stops (exit 1);
        - both have it: the comparison runs (step 4).
  4. The comparison (the SpecMgrDemo policy, carried in full - decision D26):
        a. oasdiff is a checksummed download (OASDIFF_VERSION/OASDIFF_SHA256 of
           tools/versions.env, the OSV-Scanner pattern of phase 120; Linux x86_64
           only; OASDIFF_BIN names another binary and skips the install - the test
           seam). The severity levels file (tools/breaking/oasdiff-severity-levels.txt)
           sets the level err for the removals of a response property, of a response and
           of an enum value of a response; all other levels are the defaults of oasdiff.
        b. The gate starts `oasdiff breaking <base> <revision> --fail-on ERR
           --severity-levels <file>` in a new empty folder without the OASDIFF_*
           variables (oasdiff reads a config file from its current folder, which could
           switch the check off) and takes the changes of the level `error`.
        c. For each entry of the ignore file it starts oasdiff again with that one entry
           as the ignore file; the changes that go away are the changes the entry
           ignores (the gate uses the matching of oasdiff, not its own copy of the
           rule). A change of the level `error` that no entry ignores stops the gate
           (exit 1); the message names the line the owner can add to the ignore file.
           A last start with all entries must agree with this result, or the gate stops
           with exit 2.
        d. If at least one entry is used, `info.version` of the revision must be higher
           than `info.version` of the base (Semantic Versioning 2.0.0 precedence; the
           SpecMgrDemo rule 5: base 0.x -> the minor must go up, base 1.x -> the major
           must go up), or the gate stops (exit 1).
        e. An entry that matches no change is a WARNING (exit 0; the owner removes it).
  5. The ignore file (tools/breaking/breaking-changes-ignore.txt; blank lines and `#`
     comments are not read): one entry per line with four items separated by ` | `:
     `<METHOD> <path> <the change as oasdiff names it> | <cause> | #<issue or pull
     request> | <release>`. A line that is not correct stops the gate (exit 1). The
     gate gives only the first item to oasdiff, so a comment cannot ignore a change by
     chance.

The exit codes are the house contract: 0 pass; 1 a stop (a breaking change that no
entry ignores, a used entry with a version that does not go up, an ignore file that is
not correct, a deleted contract); 2 the gate cannot decide (a base that does not exist,
a missing ignore or severity file, oasdiff that cannot read a file or whose results
disagree).

Usage: uv run --frozen python tools/gates/breaking_changes.py
  [--root DIR] [--base REF] [--contract PATH] [--ignore PATH] [--severity-levels PATH]
  --root: the repository to check (default: this repository; the tests use fixture
    git repositories).
  --base: the base of the comparison (default: $GITHUB_BASE_REF as origin/<ref>, else
    origin/dev).
  --contract: the contract path relative to the repository (default: contracts/openapi.yaml).
  --ignore: the ignore file (default: tools/breaking/breaking-changes-ignore.txt).
  --severity-levels: the severity levels file (default: tools/breaking/oasdiff-severity-levels.txt).
"""

import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import tarfile
import urllib.request
from pathlib import Path
from typing import NamedTuple

from _lib import (
    EXIT_ERROR,
    EXIT_FAIL,
    EXIT_PASS,
    REPO_ROOT,
    VERSIONS_FILE,
    GateError,
    main_wrapper,
    read_versions,
    version,
)

import yaml

# The level `error` in the JSON of oasdiff (1 info, 2 warn, 3 err).
ERROR_LEVEL = 3
OASDIFF_TIMEOUT_SECONDS = 120

# The download of oasdiff (the SpecMgrDemo model: the release file of Linux x86_64,
# the checksum from tools/versions.env, never a value from the server; the
# OSV-Scanner pattern of phase 120).
OASDIFF_URL = "https://github.com/Tufin/oasdiff/releases/download/v{version}/oasdiff_{version}_linux_amd64.tar.gz"
OASDIFF_VERSION_LINE = "oasdiff version {version}"

# The default paths (the SpecMgrDemo conventions).
DEFAULT_CONTRACT = Path("contracts") / "openapi.yaml"
DEFAULT_IGNORE = Path("tools") / "breaking" / "breaking-changes-ignore.txt"
DEFAULT_SEVERITY_LEVELS = Path("tools") / "breaking" / "oasdiff-severity-levels.txt"

# Semantic Versioning 2.0.0, the regular expression of semver.org.
SEMVER = re.compile(
    r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)"
    r"(?:-((?:0|[1-9][0-9]*|[0-9]*[a-zA-Z-][0-9a-zA-Z-]*)(?:\.(?:0|[1-9][0-9]*|[0-9]*[a-zA-Z-][0-9a-zA-Z-]*))*))?"
    r"(?:\+([0-9a-zA-Z-]+(?:\.[0-9a-zA-Z-]+)*))?"
)
# The first item of an ignore entry: the method, the path and the change as oasdiff
# names it (the SpecMgrDemo format).
CHANGE = re.compile(r"[A-Za-z]+ /\S* \S.*")
ISSUE = re.compile(r"#[0-9]+")
ENTRY_SEPARATOR = " | "

EXACT_VERSION = re.compile(r"[0-9]+(?:\.[0-9]+){1,3}")
SHA256_VALUE = re.compile(r"[0-9a-f]{64}")


class SemVer(NamedTuple):
    """A version of Semantic Versioning 2.0.0. The build metadata is not kept: it has no precedence."""

    major: int
    minor: int
    patch: int
    pre: tuple[str, ...]


class Entry(NamedTuple):
    """One entry of the ignore file (the four items of the SpecMgrDemo policy)."""

    line: int
    change: str
    cause: str
    issue: str
    release: str


class Change(NamedTuple):
    """A change of the level `error` that oasdiff found."""

    id: str
    operation: str
    path: str
    text: str


def parse_semver(text: str) -> SemVer | None:
    """Parse a version of Semantic Versioning 2.0.0. Return None if the text is not one."""
    match = SEMVER.fullmatch(text)
    if not match:
        return None
    pre = tuple(match.group(4).split(".")) if match.group(4) else ()
    return SemVer(int(match.group(1)), int(match.group(2)), int(match.group(3)), pre)


def _compare_identifiers(left: str, right: str) -> int:
    """Compare two identifiers of a pre-release (SemVer 2.0.0, point 11.4)."""
    left_numeric, right_numeric = left.isdigit(), right.isdigit()
    if left_numeric and right_numeric:
        return (int(left) > int(right)) - (int(left) < int(right))
    if left_numeric:
        return -1  # a numeric identifier is lower than an identifier with letters
    if right_numeric:
        return 1
    return (left > right) - (left < right)  # ASCII order


def compare_semver(left: SemVer, right: SemVer) -> int:
    """Return -1, 0 or 1: the precedence of two versions (SemVer 2.0.0, point 11)."""
    for first, second in ((left.major, right.major), (left.minor, right.minor), (left.patch, right.patch)):
        if first != second:
            return -1 if first < second else 1
    if not left.pre and not right.pre:
        return 0
    if not left.pre:
        return 1  # a version with no pre-release is higher than one with a pre-release
    if not right.pre:
        return -1
    for first_id, second_id in zip(left.pre, right.pre):
        result = _compare_identifiers(first_id, second_id)
        if result:
            return result
    return (len(left.pre) > len(right.pre)) - (len(left.pre) < len(right.pre))


def version_goes_up(base: SemVer, new: SemVer) -> tuple[bool, str]:
    """The version rule of the SpecMgrDemo policy. Return (met, the reason in a text).

    The version must be higher by the precedence of SemVer 2.0.0. In addition: if the
    first number of the base is 0, the second number must go up (0.1.0 to 0.2.0 is
    correct, 0.1.0 to 0.1.1 is not); if the first number of the base is not 0, the
    first number must go up. A pre-release (1.0.0-rc.1) is only a version with a lower
    precedence than the release, and it follows the same rule.
    """
    if compare_semver(new, base) <= 0:
        return False, "the new version is not higher than the version of the base"
    if base.major == 0:
        if (new.major, new.minor) > (base.major, base.minor):
            return True, "the first number of the base is 0 and the second number goes up"
        return False, "the first number of the base is 0, so the second number must go up (or the first number)"
    if new.major > base.major:
        return True, "the first number goes up"
    return False, "the first number of the base is not 0, so the first number must go up"


def parse_ignore_file(path: Path) -> tuple[list[Entry], list[str]]:
    """Read the ignore file (see the module docstring). Return the entries and the problems."""
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError) as error:
        raise GateError(f"cannot read the ignore file {path}: {error}") from error
    entries: list[Entry] = []
    problems: list[str] = []
    seen: dict[str, int] = {}
    for number, line in enumerate(lines, start=1):
        text = line.strip()
        if not text or text.startswith("#"):
            continue
        where = f"{path}, line {number}"
        parts = [part.strip() for part in text.rsplit(ENTRY_SEPARATOR, 3)]
        if len(parts) != 4 or not all(parts):
            problems.append(
                f"{where}: an entry has four items with `{ENTRY_SEPARATOR}` between them: "
                "`<METHOD> <path> <the change> | <cause> | #<issue or pull request> | <release>`"
            )
            continue
        change, cause, issue, release = parts
        if not CHANGE.fullmatch(change):
            problems.append(
                f"{where}: the first item `{change}` is not `<METHOD> <path> <the change as oasdiff names it>`"
            )
            continue
        if not ISSUE.fullmatch(issue):
            problems.append(
                f"{where}: the third item `{issue}` is not the number of an issue or a pull request (`#123`)"
            )
            continue
        if parse_semver(release) is None:
            problems.append(
                f"{where}: the fourth item `{release}` is not a release version (Semantic Versioning 2.0.0)"
            )
            continue
        key = change.lower()
        if key in seen:
            problems.append(f"{where}: the change is already in line {seen[key]}")
            continue
        seen[key] = number
        entries.append(Entry(number, change, cause, issue, release))
    return entries, problems


def oasdiff_env() -> dict[str, str]:
    """The environment for oasdiff: the same as ours, without the variables OASDIFF_* (OASDIFF_CONFIG)."""
    return {name: value for name, value in os.environ.items() if not name.upper().startswith("OASDIFF_")}


def run_oasdiff(
    oasdiff: str, base: Path, revision: Path, severity_levels: Path, ignore_lines: list[str] | None
) -> tuple[int, list[Change]]:
    """Start `oasdiff breaking` and return the exit code and the changes of the level error.

    ignore_lines is None (no ignore file) or the lines for --err-ignore. The exit code
    is 0 or 1 (the option --fail-on ERR); another exit code of oasdiff (it cannot read
    a file: 102) is a GateError. oasdiff runs in a new empty folder without the
    OASDIFF_* variables, so a config file of the repository cannot switch the check off.
    """
    with tempfile.TemporaryDirectory() as folder:
        command = [
            oasdiff,
            "breaking",
            str(base.resolve()),
            str(revision.resolve()),
            "--format",
            "json",
            "--fail-on",
            "ERR",
            "--lang",
            "en",
            "--severity-levels",
            str(severity_levels.resolve()),
        ]
        if ignore_lines is not None:
            ignore_file = Path(folder) / "ignore.txt"
            ignore_file.write_text("".join(f"{line}\n" for line in ignore_lines), encoding="utf-8")
            command += ["--err-ignore", str(ignore_file)]
        try:
            result = subprocess.run(
                command,
                cwd=folder,
                env=oasdiff_env(),
                capture_output=True,
                text=True,
                timeout=OASDIFF_TIMEOUT_SECONDS,
                check=False,
            )
        except (OSError, subprocess.SubprocessError) as error:
            raise GateError(f"oasdiff did not run: {error}") from error
    if result.returncode not in (0, 1):
        raise GateError(f"oasdiff returned exit code {result.returncode}: {(result.stderr or result.stdout).strip()}")
    try:
        data = json.loads(result.stdout)
    except ValueError as error:
        raise GateError(f"the output of oasdiff is not JSON: {error}: {result.stdout[:200]!r}") from error
    if not isinstance(data, list):
        raise GateError("the output of oasdiff is not a JSON list")
    changes: list[Change] = []
    for item in data:
        if not isinstance(item, dict) or not all(key in item for key in ("id", "text", "level")):
            raise GateError(f"an item of the output of oasdiff has not the members id, text and level: {item!r}")
        if item["level"] == ERROR_LEVEL:
            changes.append(
                Change(str(item["id"]), str(item.get("operation", "")), str(item.get("path", "")), str(item["text"]))
            )
    return result.returncode, changes


def read_version(path: Path, label: str) -> tuple[SemVer | None, str]:
    """Read `info.version` of an OpenAPI file. Return the version (None if it is not correct) and a message."""
    try:
        document = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, yaml.YAMLError) as error:
        raise GateError(f"cannot read {label} ({path}): {error}") from error
    info = document.get("info") if isinstance(document, dict) else None
    text = info.get("version") if isinstance(info, dict) else None
    if not isinstance(text, str):
        return (
            None,
            f"{label} has no `info.version` that is a text (it is {text!r}). "
            "Write it in quotes if YAML reads it as a number",
        )
    parsed = parse_semver(text)
    if parsed is None:
        return None, f"`info.version` of {label} is {text!r}, which is not a version of Semantic Versioning 2.0.0"
    return parsed, text


def suggested_line(change: Change) -> str:
    """The first item of an entry for a change: the line for --err-ignore."""
    return f"{change.operation} {change.path} {change.text}"


def display_line(change: Change) -> str:
    """The line of a change in the list of the gate and in the STOP for it.

    For a change that has an operation, it is the first item of an entry
    (suggested_line). A change without an operation has no form for an entry (the first
    item needs a method), and the gate does not give a line for the ignore file for it.
    """
    if change.operation:
        return suggested_line(change)
    if change.path:
        return f"{change.path} {change.text}"
    return change.text


def check(
    oasdiff: str, base: Path, revision: Path, ignore_file: Path, entries: list[Entry], severity_levels: Path
) -> int:
    """The comparison. See the module docstring. Return the exit code."""
    _, found = run_oasdiff(oasdiff, base, revision, severity_levels, None)
    print(f"breaking-changes: oasdiff: {len(found)} breaking change(s) (level error) between the base and the revision")
    for change in found:
        print(f"breaking-changes:   {display_line(change)} [{change.id}]")

    used: set[Change] = set()
    used_entries: list[Entry] = []
    stale: list[Entry] = []
    if found:
        for entry in entries:
            _, remaining = run_oasdiff(oasdiff, base, revision, severity_levels, [entry.change])
            ignored = set(found) - set(remaining)
            if ignored:
                used |= ignored
                used_entries.append(entry)
            else:
                stale.append(entry)
    else:
        stale = list(entries)

    unignored = [change for change in found if change not in used]
    all_code, all_remaining = run_oasdiff(oasdiff, base, revision, severity_levels, [entry.change for entry in entries])
    # Decision D31 (review fix G3): the consistency check compares the IDENTITIES of the
    # changes (the same Change equality the per-entry matching uses), not the counts: a
    # run that ignores one change and keeps another cannot pass for a run that ignores the
    # other one when the counts agree.
    expected = {change.id for change in unignored}
    remaining = {change.id for change in all_remaining}
    if (all_code == 1) != bool(unignored) or set(all_remaining) != set(unignored):
        raise GateError(
            "oasdiff with all entries does not agree with the check of each entry "
            f"(exit code {all_code}, {len(all_remaining)} change(s) left; the changes the two readings do not "
            f"share: only in the all-entries run {sorted(remaining - expected) or 'none'}, only in the per-entry "
            f"check {sorted(expected - remaining) or 'none'})"
        )

    for entry in stale:
        print(
            f"breaking-changes: WARNING {ignore_file}, line {entry.line}: the entry matches no breaking change: "
            f"`{entry.change}`. The owner removes an entry that matches no change."
        )

    if unignored:
        with_operation = [change for change in unignored if change.operation]
        without_operation = [change for change in unignored if not change.operation]
        for change in unignored:
            if change.operation:
                print(
                    f"breaking-changes: STOP breaking change that no entry ignores: "
                    f"{suggested_line(change)} [{change.id}]"
                )
            else:
                print(
                    f"breaking-changes: STOP breaking change that no entry can ignore: "
                    f"{display_line(change)} [{change.id}]"
                )
        if with_operation:
            print(
                "breaking-changes: to accept a change, the owner adds one line to the ignore file, and the "
                "version of the interface goes up in the same pull request. The line has four items, for example:\n"
                f"  {suggested_line(with_operation[0])} | <cause> | #<issue or pull request> | <release>"
            )
        if without_operation:
            print(
                "breaking-changes: this kind of change has no operation. The first item of an entry of the "
                "ignore file is `<METHOD> <path> <the change as oasdiff names it>`, and it needs a method. This "
                "change has no form for an entry, and the owner cannot accept it with an entry."
            )
        print(f"breaking-changes: RESULT: STOP. {len(unignored)} breaking change(s) have no entry in {ignore_file}.")
        return EXIT_FAIL

    if not used_entries:
        print("breaking-changes: RESULT: PASS. no breaking change.")
        return EXIT_PASS

    base_version, base_text = read_version(base, "the base file")
    new_version, new_text = read_version(revision, "the revision file")
    if base_version is None or new_version is None:
        for text in (base_text if base_version is None else "", new_text if new_version is None else ""):
            if text:
                print(f"breaking-changes: STOP {text}")
        print(
            "breaking-changes: RESULT: STOP. the breaking changes have entries, but the version of the "
            "interface cannot be compared."
        )
        return EXIT_FAIL
    met, reason = version_goes_up(base_version, new_version)
    for entry in used_entries:
        print(
            f"breaking-changes: entry in line {entry.line} is used: `{entry.change}` "
            f"({entry.issue}, ends after the release {entry.release})"
        )
    if not met:
        print(
            f"breaking-changes: STOP `info.version` is {new_text} and the version of the base is {base_text}: "
            f"{reason}. An accepted breaking change needs a higher version of the interface in the same pull "
            "request."
        )
        print(
            f"breaking-changes: RESULT: STOP. {len(used)} breaking change(s) are ignored, but the version does "
            "not go up."
        )
        return EXIT_FAIL
    print(f"breaking-changes: `info.version` goes from {base_text} to {new_text}: {reason}.")
    print(
        f"breaking-changes: RESULT: PASS. {len(used)} breaking change(s) are ignored by {len(used_entries)} "
        "entry(ies), and the version goes up."
    )
    return EXIT_PASS


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def oasdiff_version_line(binary: Path) -> str:
    """Return the first line of `oasdiff --version`, or stop."""
    try:
        completed = subprocess.run([str(binary), "--version"], capture_output=True, text=True, check=False)
    except OSError as error:
        raise GateError(f"cannot start {binary}: {error}") from error
    if completed.returncode != 0:
        raise GateError(f"{binary} does not start (--version ends with {completed.returncode})")
    return completed.stdout.splitlines()[0].strip() if completed.stdout.splitlines() else ""


def download(url: str, destination: Path) -> None:
    """Download url to destination (the test seam: the tests replace this function, the
    OASDIFF_BIN pattern of the run; decision D31)."""
    request = urllib.request.Request(url, headers={"User-Agent": "biz.dfch.CiGateCi breaking-changes"})
    with urllib.request.urlopen(request, timeout=300) as response, destination.open("wb") as handle:
        shutil.copyfileobj(response, handle)


def install_oasdiff(root: Path) -> Path:
    """Return the oasdiff binary of the pin, downloading it with the checksum when needed.

    The OSV-Scanner pattern of phase 120 (vuln_scan.install_scanner) with the tar.gz of
    the SpecMgrDemo model: Linux x86_64 only; the archive is cached in
    build/tools/oasdiff-<version>/ (the binary and the .sha256 marker of the archive
    pin) and a cached binary is used only when the marker is the pin and the version
    line names the version; the download is verified against the pin BEFORE it is
    unpacked.
    """
    versions = read_versions(root / VERSIONS_FILE)
    oasdiff_version = version(versions, "OASDIFF_VERSION")
    checksum = version(versions, "OASDIFF_SHA256")
    if not EXACT_VERSION.fullmatch(oasdiff_version):
        raise GateError(f"OASDIFF_VERSION is not an exact version: '{oasdiff_version}'")
    if not SHA256_VALUE.fullmatch(checksum):
        raise GateError(f"OASDIFF_SHA256 is not a sha256 value (64 lower case hexadecimal characters): '{checksum}'")
    if platform.system() != "Linux" or platform.machine() != "x86_64":
        raise GateError(
            "oasdiff is pinned for Linux x86_64 only (OASDIFF_SHA256 is the checksum of the linux_amd64 file). "
            f"This machine is {platform.system()} {platform.machine()}."
        )
    home = root / "build" / "tools" / f"oasdiff-{oasdiff_version}"
    binary = home / "oasdiff"
    marker = home / ".sha256"
    if binary.is_file() and marker.is_file() and marker.read_text(encoding="utf-8").strip() == checksum:
        if oasdiff_version_line(binary) == OASDIFF_VERSION_LINE.format(version=oasdiff_version):
            print(
                f"breaking-changes: oasdiff {oasdiff_version} is already installed in {home} "
                "(the sha256 of the archive is the pin)"
            )
            return binary
        print(
            "breaking-changes: WARNING: the cached oasdiff does not match the pin; it is replaced by a new download.",
            file=sys.stderr,
        )
    tools = root / "build" / "tools"
    tools.mkdir(parents=True, exist_ok=True)
    url = OASDIFF_URL.format(version=oasdiff_version)
    print(f"breaking-changes: download {url}")
    work = Path(tempfile.mkdtemp(prefix=".oasdiff.", dir=tools))
    archive = work / f"oasdiff_{oasdiff_version}_linux_amd64.tar.gz"
    try:
        download(url, archive)
        actual = sha256_file(archive)
        if actual != checksum:
            raise GateError(
                f"sha256 of the oasdiff download is {actual}, but OASDIFF_SHA256 in {VERSIONS_FILE} is {checksum}. "
                "The download is deleted; oasdiff did not start."
            )
        if home.exists():
            shutil.rmtree(home)
        home.mkdir(parents=True)
        with tarfile.open(archive, "r:gz") as tar:
            tar.extractall(home, filter="data")
        binary.chmod(0o755)
        line = oasdiff_version_line(binary)
        if line != OASDIFF_VERSION_LINE.format(version=oasdiff_version):
            shutil.rmtree(home, ignore_errors=True)
            raise GateError(f"{binary} says '{line}', but OASDIFF_VERSION in {VERSIONS_FILE} is '{oasdiff_version}'.")
        marker.write_text(f"{checksum}\n", encoding="utf-8")
    except OSError as error:
        # URLError is an OSError subclass; a plain OSError (a timeout, a failed copy)
        # during the download is the same operational failure (decision D31, review A2).
        raise GateError(f"the download of oasdiff failed: {error} (the gate needs the network)") from error
    finally:
        shutil.rmtree(work, ignore_errors=True)
    print(f"breaking-changes: oasdiff {oasdiff_version} is in {home}")
    return binary


def oasdiff_binary(root: Path) -> str:
    """The oasdiff binary: OASDIFF_BIN (the test seam) or the checksummed download."""
    seam = os.environ.get("OASDIFF_BIN")
    if seam:
        candidate = Path(seam)
        if not candidate.is_file() or not os.access(candidate, os.X_OK):
            raise GateError(f"OASDIFF_BIN names {candidate}, but it is not an executable file")
        return str(candidate)
    return str(install_oasdiff(root))


def git(args: list[str], cwd: Path) -> subprocess.CompletedProcess[str]:
    """Run git without check; return the result with text output."""
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)


def resolve_base(explicit: str | None) -> str:
    """The base of the comparison: --base, else $GITHUB_BASE_REF, else origin/dev.

    GITHUB_BASE_REF is the base branch of a pull request (a runner default variable,
    set for pull request events only): a pull request to dev compares with dev, a
    release pull request to main with main (the SpecMgrDemo justfile model).
    """
    if explicit:
        return explicit
    github_base = os.environ.get("GITHUB_BASE_REF")
    if github_base:
        return f"origin/{github_base}"
    return "origin/dev"


def main(argv: list[str]) -> int:
    root = REPO_ROOT
    explicit_base: str | None = None
    contract = DEFAULT_CONTRACT
    ignore_file = DEFAULT_IGNORE
    severity_levels = DEFAULT_SEVERITY_LEVELS
    rest = list(argv)
    positional: list[str] = []
    while rest:
        item = rest.pop(0)
        if item == "--root" and rest:
            root = Path(rest.pop(0)).resolve()
            if not root.is_dir():
                raise GateError(f"{root} is not a directory")
        elif item == "--base" and rest:
            explicit_base = rest.pop(0)
        elif item == "--contract" and rest:
            contract = Path(rest.pop(0))
        elif item == "--ignore" and rest:
            ignore_file = Path(rest.pop(0))
        elif item == "--severity-levels" and rest:
            severity_levels = Path(rest.pop(0))
        else:
            positional.append(item)
    if positional:
        print(
            "usage: breaking_changes.py [--root DIR] [--base REF] [--contract PATH] [--ignore PATH] "
            "[--severity-levels PATH]"
        )
        return EXIT_ERROR

    # The config files are resolved against the root (the --root seam; an absolute path
    # of the caller stays absolute).
    ignore_file = root / ignore_file
    severity_levels = root / severity_levels

    base = resolve_base(explicit_base)
    if git(["rev-parse", "--verify", "--quiet", f"{base}^{{commit}}"], root).returncode != 0:
        raise GateError(
            f"the base '{base}' does not exist. In CI, actions/checkout needs fetch-depth: 0 (the merge base "
            "needs the history, like commit-check); locally, give the base with --base."
        )
    merge = git(["merge-base", base, "HEAD"], root)
    if merge.returncode != 0:
        raise GateError(
            f"no merge base of '{base}' and HEAD. In CI, actions/checkout needs fetch-depth: 0 (a shallow "
            "clone has no merge base)."
        )
    merge_base = merge.stdout.strip()
    print(f"breaking-changes: base {base}, merge base {merge_base[:12]}, contract {contract}")

    at_base = git(["cat-file", "-e", f"{merge_base}:{contract}"], root).returncode == 0
    at_head = (root / contract).is_file()
    if not at_base and not at_head:
        print(
            f"breaking-changes: RESULT: PASS. the repository carries no {contract} (the base and the working "
            "tree); the breaking-changes gate runs only where a consuming repository carries an OpenAPI "
            "contract (the gate passes vacuously)."
        )
        return EXIT_PASS
    if at_base and not at_head:
        print(
            f"breaking-changes: RESULT: STOP. the base has {contract}, but the file does not exist now. A "
            "deleted OpenAPI contract is a breaking change of the whole interface."
        )
        return EXIT_FAIL
    if not at_base:
        print(
            f"breaking-changes: RESULT: PASS. the base has no {contract}, so there is nothing to compare (the "
            "pull request adds the contract)."
        )
        return EXIT_PASS

    if not ignore_file.is_file():
        raise GateError(
            f"the ignore file does not exist: {ignore_file} (the file must exist, it can have no entry; the "
            "standard ships the seed at tools/breaking/breaking-changes-ignore.txt)"
        )
    if not severity_levels.is_file():
        raise GateError(
            f"the severity levels file does not exist: {severity_levels} (the standard ships the seed at "
            "tools/breaking/oasdiff-severity-levels.txt)"
        )
    entries, problems = parse_ignore_file(ignore_file)
    if problems:
        for problem in problems:
            print(f"breaking-changes: STOP {problem}")
        print(
            f"breaking-changes: STOP: the ignore file {ignore_file} has {len(problems)} line(s) that are not correct."
        )
        return EXIT_FAIL

    binary = oasdiff_binary(root)
    with tempfile.TemporaryDirectory() as folder:
        base_file = Path(folder) / "base-openapi.yaml"
        base_content = git(["show", f"{merge_base}:{contract}"], root)
        if base_content.returncode != 0:
            raise GateError(f"cannot read {contract} at {merge_base}: {base_content.stderr.strip()}")
        base_file.write_text(base_content.stdout, encoding="utf-8")
        print(
            f"breaking-changes: compare {contract} with the file at the merge base, with the ignore file "
            f"{ignore_file} and the severity levels {severity_levels}"
        )
        return check(binary, base_file, root / contract, ignore_file, entries, severity_levels)


if __name__ == "__main__":
    main_wrapper(main)
