# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""Gate vuln-scan: the known vulnerabilities in the dependencies, with OSV-Scanner over
the SBOM files and the SpecMgrDemo baseline level gate
(feat-6-gate-improvement-1-2-0, task 120.110; REQ-002; opt-in per decision D20).

The gate is OPT-IN (D20): the mandatory nine gates stay offline and universal; this
gate needs the network (api.osv.dev and the download of the scanner). A consuming
repository enables it in its own justfile and CI (recipe-only adoption, no
standard-level switch).

What the gate does (the SpecMgrDemo model, tools/gates/vuln-scan.sh with
tools/gates/security_threshold.py):

  1. It reads the SBOM files build/sbom/*.cdx.json of `just sbom` (the recipe
     vuln-scan has sbom as a prerequisite, so the files are new) and the baseline
     tools/security/osv-baseline.txt (one line per accepted finding: the OSV
     identifier and the package, `<id> <name>@<version>`; the file must exist, also
     when it has no line).
  2. It installs OSV-Scanner with the checksummed download OSV_SCANNER_VERSION and
     OSV_SCANNER_SHA256 of tools/versions.env into build/tools/ (Linux x86_64 only,
     the SpecMgrDemo model; a cached binary is verified again against the pin - sha256
     and the version line - before it starts). OSV_SCANNER_BIN (environment) names
     another binary and skips the install (the test seam).
  3. It runs `osv-scanner scan source --no-resolve --format json --output-file <report>
     -L <file>` (one -L for each SBOM file). The scanner asks api.osv.dev (the network
     is needed) and writes the report to a temporary file; the report is NOT stored in
     the repository (the condition of the deviation of the OSV data: the repository
     keeps counts and finding identifiers only).
  4. The level gate (the SpecMgrDemo semantics):
       - a finding that is Critical or High stops in each case (exit code 1), also if
         the baseline has a line for it (a baseline line of these levels is an error of
         the feature, and the gate says so);
       - a finding that is not in the baseline stops (exit code 1);
       - a baseline line without a finding any more is a warning (exit code 0);
       - a tool failure stops (exit code 1 - fail closed): no network, a missing binary,
         a download with another checksum, an empty SBOM (OSV-Scanner exit code 128),
         a report the gate cannot read, a wrong or a twice baseline line, a
         vulnerability that no group names (the gate would not see it).
     The level of a finding is the CVSS base score of the group (max_severity): 9.0 or
     more is Critical, 7.0 to 8.9 is High, 4.0 to 6.9 is Medium, below 4.0 is Low; the
     label of the database (database_specific.severity) raises the level when it is
     higher; a finding with neither is Unknown (it stops as a new finding). The gate
     prints the findings with the level, the identifier, the package and the state
     (baseline or NEW); it prints no advisory text.

DEVIATION FROM THE HOUSE CONTRACT (the plan pins it, REQ-002): every other gate of this
repository exits 0/1/2, where 2 means an operational error (GateError). This gate exits
0 or 1 only, in every failure mode: a tool failure, a missing input, a download with
another checksum, a wrong baseline line - all stop with exit code 1 (fail closed). The
gate never exits 2; the messages on stderr say which stop it was.

Usage: uv run --frozen python tools/gates/vuln_scan.py [--root DIR]
  --root: the repository to scan (default: this repository; the tests use fixture trees).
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
import urllib.request
from dataclasses import dataclass
from pathlib import Path

from _lib import EXIT_FAIL, EXIT_PASS, REPO_ROOT, VERSIONS_FILE, GateError, read_versions, version

CRITICAL = "Critical"
HIGH = "High"
MEDIUM = "Medium"
LOW = "Low"
UNKNOWN = "Unknown"

# The levels, the highest first. The levels that stop in each case are BLOCKING.
RANK = {CRITICAL: 4, HIGH: 3, MEDIUM: 2, LOW: 1, UNKNOWN: 0}
BLOCKING = (CRITICAL, HIGH)
SUMMARY_LEVELS = (CRITICAL, HIGH, MEDIUM, LOW, UNKNOWN)

# The form of a baseline line: the OSV identifier, a space, the package with its version.
BASELINE_LINE = re.compile(r"^[A-Za-z0-9._-]+ \S+@[^\s@]+$")
EXACT_VERSION = re.compile(r"[0-9]+\.[0-9]+\.[0-9]+")
SHA256_VALUE = re.compile(r"[0-9a-f]{64}")

# The download of the scanner (the SpecMgrDemo model: the release file of Linux x86_64,
# the checksum from tools/versions.env, never a value from the server).
SCANNER_URL = "https://github.com/google/osv-scanner/releases/download/v{version}/osv-scanner_linux_amd64"
VERSION_LINE = "osv-scanner version: {version}"


class ScanError(Exception):
    """An input or a tool cannot be used (the gate stops; exit code 1, fail closed)."""


@dataclass(frozen=True)
class Finding:
    """One finding of the level gate: the key is the baseline form (`<id> <name>@<version>`)."""

    key: str
    level: str
    detail: str
    # The other baseline lines that match the finding (one line for each other identifier of the group).
    aliases: tuple[str, ...] = ()

    def lines(self) -> tuple[str, ...]:
        """Each baseline line that matches this finding (the key and the aliases)."""
        return (self.key, *self.aliases)


def level_of_score(score: float) -> str:
    if score >= 9.0:
        return CRITICAL
    if score >= 7.0:
        return HIGH
    if score >= 4.0:
        return MEDIUM
    if score > 0.0:
        return LOW
    return UNKNOWN


def level_of_label(label: object) -> str:
    mapping = {"CRITICAL": CRITICAL, "HIGH": HIGH, "MODERATE": MEDIUM, "MEDIUM": MEDIUM, "LOW": LOW}
    return mapping.get(str(label).strip().upper(), UNKNOWN)


def higher(first: str, second: str) -> str:
    return first if RANK[first] >= RANK[second] else second


def findings_osv(data: object, path: Path) -> list[Finding]:
    """Return the findings of one OSV-Scanner report (the reader of security_threshold.py)."""
    if not isinstance(data, dict) or not isinstance(data.get("results"), list):
        raise ScanError(f"{path}: the report of OSV-Scanner has no list `results`")
    findings: dict[str, Finding] = {}
    for result in data["results"]:
        for package in result.get("packages", []) if isinstance(result, dict) else []:
            info = package.get("package", {})
            name, pkg_version = info.get("name"), info.get("version")
            if not isinstance(name, str) or not isinstance(pkg_version, str) or not name or not pkg_version:
                raise ScanError(f"{path}: a package of the report of OSV-Scanner has no name or no version")
            labels: dict[str, str] = {}
            vulnerability_ids: set[str] = set()
            for vulnerability in package.get("vulnerabilities", []):
                if not isinstance(vulnerability.get("id"), str) or not vulnerability["id"]:
                    raise ScanError(f"{path}: a vulnerability of {name}@{pkg_version} has no identifier")
                vulnerability_ids.add(vulnerability["id"])
                label = (vulnerability.get("database_specific") or {}).get("severity")
                if label is not None:
                    labels[vulnerability["id"]] = str(label)
            covered: set[str] = set()
            for group in package.get("groups", []):
                ids = group.get("ids") or []
                if not ids or not all(isinstance(item, str) and item for item in ids):
                    raise ScanError(f"{path}: a group of {name}@{pkg_version} has no identifier")
                covered.update(ids)
                covered.update(item for item in group.get("aliases") or [] if isinstance(item, str))
            # Fail closed: a vulnerability that no group names would have no finding, and the gate would pass.
            uncovered = sorted(vulnerability_ids - covered)
            if uncovered:
                raise ScanError(
                    f"{path}: {name}@{pkg_version} has {len(uncovered)} vulnerabilit(ies) that no group names "
                    f"({', '.join(uncovered)}); the gate would not see them"
                )
            for group in package.get("groups", []):
                ids = group["ids"]
                identifier = sorted(ids)[0]
                level, detail = UNKNOWN, "no score"
                try:
                    score = float(group.get("max_severity"))
                except TypeError, ValueError:
                    score = None
                if score is not None:
                    level, detail = level_of_score(score), f"CVSS {score:.1f}"
                for item in ids:
                    if item in labels:
                        level = higher(level, level_of_label(labels[item]))
                key = f"{identifier} {name}@{pkg_version}"
                aliases = tuple(f"{item} {name}@{pkg_version}" for item in sorted(set(ids)) if item != identifier)
                previous = findings.get(key)
                if previous is None or RANK[level] > RANK[previous.level]:
                    findings[key] = Finding(key, level, detail, aliases)
    return list(findings.values())


def read_baseline(path: Path) -> list[tuple[int, str]]:
    """Return the (line number, line) of the baseline; stop on a wrong or a twice line."""
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as error:
        raise ScanError(f"the baseline file cannot be read: {path} ({error.strerror})") from error
    except ValueError as error:  # UnicodeDecodeError: bytes that are not UTF-8
        raise ScanError(f"the baseline file is not text in UTF-8: {path} ({type(error).__name__})") from error
    lines: list[tuple[int, str]] = []
    seen: dict[str, int] = {}
    for number, raw in enumerate(text.splitlines(), start=1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if not BASELINE_LINE.fullmatch(line):
            raise ScanError(
                f"{path}:{number}: the line is not of the form `<OSV identifier> <package>@<version>`: {line}"
            )
        if line in seen:
            raise ScanError(f"{path}:{number}: the line is twice in the baseline (first at line {seen[line]}): {line}")
        seen[line] = number
        lines.append((number, line))
    return lines


def level_gate(baseline_path: Path, report_paths: list[Path]) -> int:
    """The level gate (the decide() of security_threshold.py). Return 0 (pass) or 1 (stop).

    It prints the findings with the level, the identifier, the package and the state
    (baseline or NEW), and the verdict. It raises ScanError for an input that cannot be
    used (a fail-closed stop of the caller).
    """
    baseline = read_baseline(baseline_path)
    baseline_keys = {line for _, line in baseline}
    merged: dict[str, Finding] = {}
    for report_path in report_paths:
        try:
            data = json.loads(report_path.read_text(encoding="utf-8"))
        except OSError as error:
            raise ScanError(f"the report file cannot be read: {report_path} ({error.strerror})") from error
        except ValueError as error:
            raise ScanError(f"the report file is not JSON: {report_path} ({error})")
        try:
            reported = findings_osv(data, report_path)
        except (AttributeError, TypeError, KeyError, IndexError) as error:
            # A node of another JSON type than the reader expects (for example a string for a package).
            raise ScanError(
                f"{report_path}: the report of OSV-Scanner has a form that the gate cannot read ({error})"
            ) from error
        for finding in reported:
            previous = merged.get(finding.key)
            if previous is None or RANK[finding.level] > RANK[previous.level]:
                merged[finding.key] = finding
    findings = sorted(merged.values(), key=lambda item: (-RANK[item.level], item.key))

    counts = {level: sum(1 for item in findings if item.level == level) for level in SUMMARY_LEVELS}
    parts = [f"{counts[level]} {level}" for level in SUMMARY_LEVELS if counts[level]]
    print(
        f"SUMMARY: OSV-Scanner: {len(findings)} finding(s) ({', '.join(parts) or 'none'}); "
        f"baseline {baseline_path.name}: {len(baseline)} line(s)"
    )

    def in_baseline(item: Finding) -> bool:
        return any(line in baseline_keys for line in item.lines())

    matching = {line for item in findings for line in item.lines()}
    for finding in findings:
        state = "baseline" if in_baseline(finding) else "NEW"
        print(f"  {finding.level:<13} {state:<8} {finding.key} ({finding.detail})")

    new = [item for item in findings if not in_baseline(item)]
    blocking = [item for item in findings if item.level in BLOCKING]
    bad_lines = [item for item in blocking if in_baseline(item)]
    stale = [line for _, line in baseline if line not in matching]

    for line in stale:
        print(
            f"WARNING: the baseline line has no finding any more, so the baseline can be made smaller: {line}",
            file=sys.stderr,
        )
    for item in bad_lines:
        print(
            f"ERROR OF THE FEATURE: the baseline has a line for a finding that is {item.level} (the baseline must have "
            f"no line of the levels {' or '.join(BLOCKING)}): {item.key}",
            file=sys.stderr,
        )
    for item in blocking:
        print(f"STOP: a finding that is {item.level} stops in each case: {item.key} ({item.detail})", file=sys.stderr)
    for item in new:
        if item.level not in BLOCKING:
            print(
                f"STOP: a new finding that is not in the baseline ({item.level}): {item.key} ({item.detail})",
                file=sys.stderr,
            )

    if new or blocking:
        print(
            f"RESULT: STOP. {len(new)} new finding(s), {len(blocking)} finding(s) that are Critical or High, "
            f"{len(stale)} old baseline line(s)."
        )
        return EXIT_FAIL
    print(
        f"RESULT: PASS. {len(findings)} finding(s), all in the baseline, none Critical or High; "
        f"{len(stale)} old baseline line(s)."
    )
    return EXIT_PASS


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def scanner_version_line(binary: Path) -> str:
    """Return the first line of `osv-scanner --version`, or stop."""
    try:
        completed = subprocess.run([str(binary), "--version"], capture_output=True, text=True, check=False)
    except OSError as error:
        raise ScanError(f"cannot start {binary}: {error}") from error
    if completed.returncode != 0:
        raise ScanError(f"{binary} does not start (--version ends with {completed.returncode})")
    return completed.stdout.splitlines()[0].strip() if completed.stdout.splitlines() else ""


def download(url: str, destination: Path) -> None:
    """Download url to destination (the test seam: the tests replace this function, the
    OSV_SCANNER_BIN pattern of the run; decision D31)."""
    request = urllib.request.Request(url, headers={"User-Agent": "biz.dfch.CiGateCi vuln-scan"})
    with urllib.request.urlopen(request, timeout=120) as response, destination.open("wb") as handle:
        shutil.copyfileobj(response, handle)


def install_scanner(root: Path) -> Path:
    """Return the OSV-Scanner binary of the pin, downloading it with the checksum when needed.

    The SpecMgrDemo model (install_osv_scanner in _security.sh): Linux x86_64 only; a
    cached binary in build/tools/osv-scanner-<version>/ is used only when its sha256 is
    OSV_SCANNER_SHA256 and its version line names OSV_SCANNER_VERSION (a changed or an
    old cache is replaced by a new download); the download is verified against the pin
    BEFORE the binary becomes executable.
    """
    versions = read_versions(root / VERSIONS_FILE)
    scanner_version = version(versions, "OSV_SCANNER_VERSION")
    checksum = version(versions, "OSV_SCANNER_SHA256")
    if not EXACT_VERSION.fullmatch(scanner_version):
        raise ScanError(f"OSV_SCANNER_VERSION is not an exact version: '{scanner_version}'")
    if not SHA256_VALUE.fullmatch(checksum):
        raise ScanError(
            f"OSV_SCANNER_SHA256 is not a sha256 value (64 lower case hexadecimal characters): '{checksum}'"
        )
    if platform.system() != "Linux" or platform.machine() != "x86_64":
        raise ScanError(
            f"OSV-Scanner is pinned for Linux x86_64 only (OSV_SCANNER_SHA256 is the checksum of the "
            f"linux_amd64 file). This machine is {platform.system()} {platform.machine()}."
        )
    home = root / "build" / "tools"
    target = home / f"osv-scanner-{scanner_version}"
    binary = target / "osv-scanner"

    if binary.exists():
        if sha256_file(binary) == checksum and scanner_version_line(binary) == VERSION_LINE.format(
            version=scanner_version
        ):
            print(
                f"vuln-scan: OSV-Scanner {scanner_version} is already installed in {target} "
                "(the sha256 of the binary is the pin)"
            )
            return binary
        print(
            f"vuln-scan: WARNING: the cached {binary} does not match the pin; it is replaced by a new download.",
            file=sys.stderr,
        )

    home.mkdir(parents=True, exist_ok=True)
    url = SCANNER_URL.format(version=scanner_version)
    print(f"vuln-scan: download {url}")
    work = Path(tempfile.mkdtemp(prefix=".osv-scanner.", dir=home))
    download_path = work / "osv-scanner"
    try:
        download(url, download_path)
        actual = sha256_file(download_path)
        if actual != checksum:
            raise ScanError(
                f"sha256 of the OSV-Scanner download is {actual}, but OSV_SCANNER_SHA256 in {VERSIONS_FILE} is "
                f"{checksum}. The download is deleted; the scanner did not start."
            )
        download_path.chmod(0o755)
        if target.exists():
            shutil.rmtree(target)
        target.mkdir(parents=True)
        shutil.move(str(download_path), str(binary))
        line = scanner_version_line(binary)
        if line != VERSION_LINE.format(version=scanner_version):
            shutil.rmtree(target, ignore_errors=True)
            raise ScanError(
                f"{binary} says '{line}', but OSV_SCANNER_VERSION in {VERSIONS_FILE} is '{scanner_version}'."
            )
    except OSError as error:
        # URLError is an OSError subclass; a plain OSError (a timeout, a failed copy)
        # during the download is the same operational stop (decision D31, review A2).
        # The gate fails closed: the stop is a ScanError (exit 1), its contract.
        raise ScanError(f"the download of OSV-Scanner failed: {error} (the gate needs the network)") from error
    finally:
        shutil.rmtree(work, ignore_errors=True)
    print(f"vuln-scan: OSV-Scanner {scanner_version} is in {target}")
    return binary


def run_scanner(root: Path, binary: Path, sbom_files: list[Path], report: Path) -> int:
    """Run OSV-Scanner over the SBOM files; return its exit code (the output streams to the console)."""
    command = [str(binary), "scan", "source", "--no-resolve", "--format", "json", "--output-file", str(report)]
    for sbom in sbom_files:
        command += ["-L", str(sbom)]
    print(f"vuln-scan: OSV-Scanner: {len(sbom_files)} SBOM file(s) (online query of api.osv.dev)")
    try:
        return subprocess.run(command, cwd=root, check=False).returncode
    except OSError as error:
        raise ScanError(f"cannot start {binary}: {error}") from error


def main(argv: list[str]) -> int:
    try:
        return run_main(argv)
    except ScanError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return EXIT_FAIL
    except GateError as error:
        print(f"ERROR: {error}", file=sys.stderr)  # fail closed: an operational error stops with 1, not with 2
        return EXIT_FAIL
    except Exception as error:  # noqa: BLE001 - the gate fails closed: a bug must never end as a pass
        print(f"ERROR: internal error of the gate ({type(error).__name__}: {error})", file=sys.stderr)
        return EXIT_FAIL


def run_main(argv: list[str]) -> int:
    root = REPO_ROOT
    if argv[:1] == ["--root"] and len(argv) == 2:
        root = Path(argv[1]).resolve()
        if not root.is_dir():
            raise ScanError(f"{root} is not a directory")
    elif argv:
        print("usage: vuln_scan.py [--root DIR]", file=sys.stderr)
        return EXIT_FAIL

    sbom_dir = root / "build" / "sbom"
    sbom_files = sorted(sbom_dir.glob("*.cdx.json")) if sbom_dir.is_dir() else []
    if not sbom_files:
        raise ScanError(
            f"{sbom_dir} has no *.cdx.json file. There is nothing to scan, and a scan of nothing must not pass: "
            "run `just sbom` first (the recipe vuln-scan does it)."
        )
    baseline = root / "tools" / "security" / "osv-baseline.txt"
    if not baseline.is_file():
        raise ScanError(
            f"the baseline file does not exist: {baseline}. The file must exist (it can have no line). "
            "The gate does not pass without it."
        )

    binary = os.environ.get("OSV_SCANNER_BIN")
    if binary:
        candidate = Path(binary)
        if not candidate.is_file() or not os.access(candidate, os.X_OK):
            raise ScanError(f"OSV_SCANNER_BIN names {candidate}, but it is not an executable file")
    else:
        binary = str(install_scanner(root))

    handle, report_name = tempfile.mkstemp(prefix="osv-report-", suffix=".json")
    os.close(handle)
    report = Path(report_name)
    try:
        code = run_scanner(root, Path(binary), sbom_files, report)
        if code == 0:
            print("vuln-scan: OSV-Scanner: no finding (exit code 0).")
        elif code == 1:
            print("vuln-scan: OSV-Scanner: FINDINGS (exit code 1). The level gate decides next.")
        else:
            raise ScanError(
                f"FAILURE OF THE TOOL: OSV-Scanner ended with exit code {code} (0 no vulnerability, 1 vulnerabilities "
                "found; every other code is a failure: 127 general error, for example no network, 128 no packages "
                "found). This is not a finding, so the gate stops."
            )
        if not report.is_file():
            raise ScanError(f"OSV-Scanner did not write the report {report}")
        status = level_gate(baseline, [report])
        print(
            "vuln-scan: Data: OSV.dev (https://osv.dev). The records come from several sources with their own "
            "licenses. The report is not stored: the repository keeps counts and finding identifiers only "
            "(the SpecMgrDemo model)."
        )
        return status
    finally:
        report.unlink(missing_ok=True)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
