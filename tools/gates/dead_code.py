# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""Gate dead-code: the dead code of the consuming repository, per language pack
(feat-6-gate-improvement-1-2-0, tasks 130.100/130.110/130.120; REQ-003, REQ-004).

What the gate does:

  1. It detects the languages of the repository at its root - the manifest markers of
     the SBOM builder (tools/gates/sbom.py), with the markers of task 130.100:
       * python: pyproject.toml or uv.lock;
       * dotnet: a *.csproj, *.sln or *.slnx file;
       * java: pom.xml, build.gradle or build.gradle.kts;
       * js-ts: package.json;
       * lua: a *.lua file or a .luacheckrc;
       * sql: a *.sql file.
     A repository without a marker of any pack has no dead code to find; the gate
     passes with the message "no language" (the SBOM builder writes an empty SBOM for
     a repository without manifests).
  2. It runs the configured per-pack tool (the pins of tools/versions.env):
       * python: vulture (the SpecMgr precedent) with the pinned uvx version, over the
         repository with the standard noise exclusions and --min-confidence 60 (the
         SpecMgr invocation); the whitelist packs/python/deadcode-whitelist (its *.py
         files are scanned with the repository) removes findings;
       * dotnet: roe dead-code. The consuming repository pins roe in its dotnet tool
         manifest (.config/dotnet-tools.json or dotnet-tools.json; the pinning rule: a
         pinned dotnet tool manifest); the gate verifies that the manifest pins
         ROE_VERSION, runs `dotnet tool restore` and `dotnet roe dead-code`. The
         roe.json config (entryPoints, roots, deadCode.ignore) removes findings;
       * java: PMD with a generated unusedcode ruleset (the Unused* rules of PMD 7;
         PMD 7 has no single unusedcode ruleset). PMD is a checksummed download
         (PMD_VERSION/PMD_SHA256, the OSV-Scanner pattern of phase 120) and runs on
         the JVM. The PMD suppressions (@SuppressWarnings("PMD.<Rule>")) remove
         findings;
       * js-ts: knip, the pinned npm package (KNIP_VERSION; the cdxgen pattern of
         phase 120: the gate installs it into build/tools/knip with npm). The
         knip.json ignores remove findings;
       * lua: luacheck, a checksummed download of the Linux x86_64 binary
         (LUACHECK_VERSION/LUACHECK_SHA256, the OSV-Scanner pattern; the gate runs on
         Linux x86_64 only, like OSV-Scanner). The gate runs luacheck at the root, so
         the .luacheckrc of the root applies (the luacheck config convention: the
         config is discovered from the working directory); it removes findings.
  3. SQL is DEFERRED: no viable tooling exists. Where *.sql files are detected the
     gate prints "SQL: deferred - no viable tooling" (informational) and NEVER fails
     on it.

BLOCKING BY DEFAULT (task 130.110): exit code 1 on any finding, no WARN mode. A
finding is removed only through explicit per-pack configuration - the suppression
surfaces above; the gate cannot silently rot. The exit codes are the house contract:
0 pass, 1 at least one finding, 2 an operational error (a pin missing, a tool
missing, a tool failure).

The gate checks EVERY detected language before it stops (decision D31, review fix G1): an
operational error of one language (a download failure, a pin mismatch) does not hide the
findings of the other languages - the ERROR lines report the languages the gate cannot
decide about, the STOP reports the findings. A run with findings exits 1 (the findings are
the outcome it can decide); a run without findings but with an operational error exits 2.

Usage: uv run --frozen python tools/gates/dead_code.py [--root DIR]
  --root: the repository to check (default: this repository; the tests use fixture
    trees and runtime-built scratch repos).
"""

import hashlib
import json
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.request
import zipfile
from pathlib import Path

from _lib import (
    EXIT_ERROR,
    EXIT_FAIL,
    EXIT_PASS,
    REPO_ROOT,
    UTF8_ENV,
    VERSIONS_FILE,
    GateError,
    main_wrapper,
    read_versions,
    run,
    version,
)

EXACT_VERSION = re.compile(r"[0-9]+(?:\.[0-9]+){1,3}")
SHA256_VALUE = re.compile(r"[0-9a-f]{64}")

# The languages, in the run order (the detection order of detect_languages).
PYTHON = "python"
DOTNET = "dotnet"
JAVA = "java"
JS_TS = "js-ts"
LUA = "lua"
SQL = "sql"

# The whitelist surface of the python pack (the plan, REQ-003): the *.py files of this
# directory are scanned with the repository; a bare name or attribute reference in them
# marks the name as used (the SpecMgr whitelist model).
PYTHON_WHITELIST_DIR = Path("packs") / "python" / "deadcode-whitelist"

# The vulture invocation (the SpecMgr precedent: --min-confidence 60). The noise
# directories are dependency and build output, never first-party code; the patterns
# match absolute paths (vulture --exclude).
VULTURE_MIN_CONFIDENCE = "60"
VULTURE_EXCLUDES = (
    "*/.venv/*",
    "*/venv/*",
    "*/.tox/*",
    "*/build/*",
    "*/dist/*",
    "*/node_modules/*",
    "*/__pycache__/*",
    "*/.pytest_cache/*",
    "*/.mypy_cache/*",
    "*/.ruff_cache/*",
    "*/site-packages/*",
    "*/.git/*",
)
# The vulture exit codes: 0 no dead code, 1 invalid input, 2 invalid command line
# arguments, 3 dead code found.
VULTURE_FOUND = 3

# The dotnet tool manifests, in the search order (the pinning rule: a pinned dotnet
# tool manifest).
DOTNET_MANIFESTS = (Path(".config") / "dotnet-tools.json", Path("dotnet-tools.json"))

# The PMD download (the OSV-Scanner pattern of phase 120: the checksummed download of
# the release archive, PMD_SHA256 is the sha256 of pmd-dist-<version>-bin.zip).
PMD_URL = "https://github.com/pmd/pmd/releases/download/pmd_releases/{version}/pmd-dist-{version}-bin.zip"
PMD_VERSION_PREFIX = "PMD {version} "
# The unused-code rules of PMD 7 (the Unused* rules of the bestpractices and
# errorprone categories; PMD 7 has no single unusedcode ruleset, the gate generates
# it into build/tools/pmd-<version>/).
PMD_RULESET = """<?xml version="1.0" encoding="UTF-8"?>
<ruleset name="unusedcode" xmlns="http://pmd.sourceforge.net/ruleset/2.0.0">
    <description>The unused-code rules of the dead-code gate (generated by tools/gates/dead_code.py).</description>
    <rule ref="category/java/bestpractices.xml/UnusedAssignment"/>
    <rule ref="category/java/bestpractices.xml/UnusedFormalParameter"/>
    <rule ref="category/java/bestpractices.xml/UnusedLabel"/>
    <rule ref="category/java/bestpractices.xml/UnusedLocalVariable"/>
    <rule ref="category/java/bestpractices.xml/UnusedPrivateField"/>
    <rule ref="category/java/bestpractices.xml/UnusedPrivateMethod"/>
    <rule ref="category/java/errorprone.xml/UnusedNullCheckInEquals"/>
    <rule ref="category/java/errorprone.xml/UnusedReturnValue"/>
</ruleset>
"""
# The PMD exit codes of `pmd check`: 0 no violation, 4 violations found.
PMD_FOUND = 4

# The knip install (the cdxgen pattern of phase 120: the pinned npm package version,
# installed into build/tools/knip with npm).
KNIP_PACKAGE = "knip"

# The luacheck download (the OSV-Scanner pattern: the checksummed download of the
# Linux x86_64 release binary, LUACHECK_SHA256 is the sha256 of the file `luacheck`
# of the release v<version>).
LUACHECK_URL = "https://github.com/lunarmodules/luacheck/releases/download/v{version}/luacheck"
LUACHECK_VERSION_LINE = "Luacheck: {version}"
# The luacheck exit codes: 0 no warning, 1 warnings, 2 errors (a Lua syntax error).
LUACHECK_FOUND = 1


def detect_languages(root: Path) -> list[str]:
    """Return the languages the root markers name, in the run order.

    The detection reads the markers at the root (the sbom.py detection precedent); a
    project nested without a root marker is not detected - the consuming repository
    keeps its anchor (the manifest or the solution) at the root.
    """
    languages: list[str] = []
    if (root / "pyproject.toml").is_file() or (root / "uv.lock").is_file():
        languages.append(PYTHON)
    if any(root.glob("*.csproj")) or any(root.glob("*.sln")) or any(root.glob("*.slnx")):
        languages.append(DOTNET)
    if (root / "pom.xml").is_file() or (root / "build.gradle").is_file() or (root / "build.gradle.kts").is_file():
        languages.append(JAVA)
    if (root / "package.json").is_file():
        languages.append(JS_TS)
    if any(root.glob("*.lua")) or (root / ".luacheckrc").is_file():
        languages.append(LUA)
    if any(root.glob("*.sql")):
        languages.append(SQL)
    return languages


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download(url: str, destination: Path) -> None:
    request = urllib.request.Request(url, headers={"User-Agent": "biz.dfch.CiGateCi dead-code"})
    with urllib.request.urlopen(request, timeout=300) as response, destination.open("wb") as handle:
        shutil.copyfileobj(response, handle)


def run_python(root: Path, versions: dict[str, str]) -> int:
    """Run vulture over the repository (the SpecMgr precedent). Return 0 or 1."""
    vulture_version = version(versions, "VULTURE_VERSION")
    whitelist = root / PYTHON_WHITELIST_DIR
    if whitelist.is_dir():
        print(f"dead-code: python: whitelist {PYTHON_WHITELIST_DIR} (scanned with the repository)")
    print(f"dead-code: python: vulture {vulture_version} (uvx) over {root}")
    code = run(
        [
            "uvx",
            "--quiet",
            f"vulture=={vulture_version}",
            str(root),
            "--min-confidence",
            VULTURE_MIN_CONFIDENCE,
            "--exclude",
            ",".join(VULTURE_EXCLUDES),
        ],
        cwd=root,
        env=UTF8_ENV,
    )
    if code == 0:
        return EXIT_PASS
    if code == VULTURE_FOUND:
        return EXIT_FAIL
    raise GateError(
        f"vulture ended with exit code {code} (0 no dead code, 3 dead code found; every other code is a "
        "failure: 1 invalid input, 2 invalid command line arguments)"
    )


def roe_manifest_version(root: Path) -> tuple[Path, str | None]:
    """Return the dotnet tool manifest of the repository and the roe version it pins."""
    manifest = next((root / path for path in DOTNET_MANIFESTS if (root / path).is_file()), None)
    if manifest is None:
        raise GateError(
            "a *.csproj, *.sln or *.slnx file exists, but the repository has no dotnet tool manifest "
            f"({DOTNET_MANIFESTS[0]} or {DOTNET_MANIFESTS[1]}). The consuming repository pins roe in its "
            "manifest (packs/dotnet/README.md): `dotnet new tool-manifest` and "
            "`dotnet tool install --local roe --version <ROE_VERSION>`."
        )
    try:
        data = json.loads(manifest.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise GateError(f"cannot read the dotnet tool manifest {manifest}: {error}") from error
    entry = data.get("tools", {}).get("roe") if isinstance(data, dict) else None
    pinned = entry.get("version") if isinstance(entry, dict) else None
    return manifest, pinned if isinstance(pinned, str) else None


def run_dotnet(root: Path, versions: dict[str, str]) -> int:
    """Run roe dead-code over the repository. Return 0 or 1."""
    roe_version = version(versions, "ROE_VERSION")
    manifest, pinned = roe_manifest_version(root)
    if pinned != roe_version:
        raise GateError(
            f"{manifest.relative_to(root)} pins roe {pinned!r}, but ROE_VERSION in {VERSIONS_FILE} is "
            f"{roe_version!r}. Update the manifest (packs/dotnet/README.md): `dotnet tool update --local "
            f"roe --version {roe_version}`."
        )
    if shutil.which("dotnet") is None:
        raise GateError("dotnet is not installed (the gate runs `dotnet tool restore` and `dotnet roe`)")
    code = run(["dotnet", "tool", "restore"], cwd=root)
    if code != 0:
        raise GateError(f"`dotnet tool restore` ended with exit code {code}; roe {roe_version} is not installed")
    print(f"dead-code: dotnet: roe {roe_version} (dotnet tool manifest {manifest.relative_to(root)}) over {root}")
    code = run(["dotnet", "roe", "dead-code", "."], cwd=root)
    if code == 0:
        return EXIT_PASS
    if code == 1:
        return EXIT_FAIL
    raise GateError(
        f"roe dead-code ended with exit code {code} (0 no finding, 1 findings; every other code is a failure)"
    )


def pmd_home(root: Path, pmd_version: str) -> Path:
    """Return the PMD cache directory of the pin (the OSV-Scanner pattern)."""
    return root / "build" / "tools" / f"pmd-{pmd_version}"


def pmd_version_line(binary: Path) -> str:
    """Return the version line of `pmd --version` (the line after the ASCII banner), or stop."""
    try:
        completed = subprocess.run([str(binary), "--version"], capture_output=True, text=True, check=False)
    except OSError as error:
        raise GateError(f"cannot start {binary}: {error}") from error
    if completed.returncode != 0:
        raise GateError(f"{binary} does not start (--version ends with {completed.returncode})")
    for line in completed.stdout.splitlines():
        if line.startswith("PMD "):
            return line.strip()
    return ""


def install_pmd(root: Path, pmd_version: str, checksum: str) -> Path:
    """Return the PMD binary of the pin, downloading it with the checksum when needed.

    The OSV-Scanner pattern of phase 120: the archive is cached in
    build/tools/pmd-<version>/ and a cached archive is verified again against the pin
    (its sha256 AND the version line of the extracted binary - the luacheck/OSV pattern,
    the review fix round C1) before it is used; the download is verified against the pin
    BEFORE it replaces the cache; a wrong or an old cache is replaced by a new download.
    """
    home = pmd_home(root, pmd_version)
    archive = home / f"pmd-dist-{pmd_version}-bin.zip"
    extracted = home / f"pmd-bin-{pmd_version}"
    binary = extracted / "bin" / "pmd"
    if archive.is_file() and binary.is_file():
        # The reuse check verifies the archive checksum AND the version line of the
        # extracted binary (decision D31, review nit C1): a cache whose binary is from
        # another version or does not start is replaced by a new download.
        if sha256_file(archive) == checksum and pmd_version_line(binary).startswith(
            PMD_VERSION_PREFIX.format(version=pmd_version)
        ):
            print(f"dead-code: PMD {pmd_version} is already installed in {home} (the sha256 of the archive is the pin)")
            return binary
        print(
            "dead-code: WARNING: the cached PMD archive does not match the pin; it is replaced by a new download.",
            file=sys.stderr,
        )
    tools = root / "build" / "tools"
    tools.mkdir(parents=True, exist_ok=True)
    home.mkdir(parents=True, exist_ok=True)
    url = PMD_URL.format(version=pmd_version)
    print(f"dead-code: download {url}")
    work = Path(tempfile.mkdtemp(prefix=".pmd.", dir=tools))
    archive_download = work / archive.name
    try:
        download(url, archive_download)
        actual = sha256_file(archive_download)
        if actual != checksum:
            raise GateError(
                f"sha256 of the PMD download is {actual}, but PMD_SHA256 in {VERSIONS_FILE} is {checksum}. "
                "The download is deleted; PMD did not start."
            )
        shutil.move(str(archive_download), str(archive))
        if extracted.exists():
            shutil.rmtree(extracted)
        with zipfile.ZipFile(archive) as zf:
            zf.extractall(home)
        binary.chmod(0o755)
        line = pmd_version_line(binary)
        if not line.startswith(PMD_VERSION_PREFIX.format(version=pmd_version)):
            shutil.rmtree(home, ignore_errors=True)
            raise GateError(f"{binary} says '{line}', but PMD_VERSION in {VERSIONS_FILE} is '{pmd_version}'.")
    except OSError as error:
        # URLError is an OSError subclass; a plain OSError (a timeout, a failed copy)
        # during the download is the same operational failure (decision D31, review A2).
        raise GateError(f"the download of PMD failed: {error} (the gate needs the network)") from error
    finally:
        shutil.rmtree(work, ignore_errors=True)
    print(f"dead-code: PMD {pmd_version} is in {home}")
    return binary


def run_java(root: Path, versions: dict[str, str]) -> int:
    """Run PMD with the generated unusedcode ruleset over the repository. Return 0 or 1."""
    pmd_version = version(versions, "PMD_VERSION")
    checksum = version(versions, "PMD_SHA256")
    if not EXACT_VERSION.fullmatch(pmd_version):
        raise GateError(f"PMD_VERSION is not an exact version: '{pmd_version}'")
    if not SHA256_VALUE.fullmatch(checksum):
        raise GateError(f"PMD_SHA256 is not a sha256 value (64 lower case hexadecimal characters): '{checksum}'")
    if shutil.which("java") is None:
        raise GateError("java is not installed (PMD runs on the JVM; the java pack documents the toolchain)")
    binary = install_pmd(root, pmd_version, checksum)
    ruleset = pmd_home(root, pmd_version) / "unusedcode.xml"
    ruleset.write_text(PMD_RULESET, encoding="utf-8")
    print(f"dead-code: java: PMD {pmd_version} (checksummed download) with the unusedcode ruleset over {root}")
    code = run(
        [str(binary), "check", "-d", ".", "-R", str(ruleset), "-f", "text", "--no-cache", "--no-progress"],
        cwd=root,
    )
    if code == 0:
        return EXIT_PASS
    if code == PMD_FOUND:
        return EXIT_FAIL
    raise GateError(f"PMD ended with exit code {code} (0 no violation, 4 violations; every other code is a failure)")


def knip_bin(root: Path, knip_version: str) -> Path:
    """Return the knip binary of the pin, installing it into build/tools/knip when needed.

    The cdxgen pattern of phase 120 (sbom.py): the installed version is read from
    node_modules/knip/package.json; a binary of another version is replaced by a new
    install (`npm install --prefix build/tools/knip knip@<pin>`, the pinning rule: a
    pinned npm package version).
    """
    tool_dir = root / "build" / "tools" / KNIP_PACKAGE
    package = tool_dir / "node_modules" / KNIP_PACKAGE / "package.json"
    binary = tool_dir / "node_modules" / ".bin" / KNIP_PACKAGE
    if binary.is_file() and package.is_file():
        try:
            installed = json.loads(package.read_text(encoding="utf-8")).get("version")
        except (OSError, ValueError) as error:
            raise GateError(f"cannot read the version of the installed knip ({package}): {error}") from error
        if installed == knip_version:
            return binary
        print(f"dead-code: the installed knip is {installed}, but the pin is {knip_version}; it is replaced.")
    npm = shutil.which("npm")
    if npm is None:
        raise GateError(
            "npm is not installed (the gate installs the knip package with it; the node of the machine or of "
            "the runner provides npm)"
        )
    code = run(
        [
            npm,
            "install",
            "--prefix",
            str(tool_dir),
            f"{KNIP_PACKAGE}@{knip_version}",
            "--no-audit",
            "--no-fund",
            "--loglevel=error",
            # The install does not need lifecycle scripts (knip carries none, verified
            # 2026-12-29; decision D31, review fix G4): --ignore-scripts keeps the install
            # supply-chain-safe, like the frozen install of the js-ts pack.
            "--ignore-scripts",
        ],
        cwd=root,
    )
    if code != 0:
        raise GateError(f"`npm install` ended with exit code {code}; knip {knip_version} did not install")
    if not binary.is_file():
        raise GateError(f"{binary} does not exist after the install; knip did not start")
    return binary


def run_js_ts(root: Path, versions: dict[str, str]) -> int:
    """Run knip over the repository. Return 0 or 1."""
    knip_version = version(versions, "KNIP_VERSION")
    binary = knip_bin(root, knip_version)
    print(f"dead-code: js-ts: knip {knip_version} (npm package) over {root}")
    code = run([str(binary)], cwd=root)
    if code == 0:
        return EXIT_PASS
    if code == 1:
        return EXIT_FAIL
    raise GateError(f"knip ended with exit code {code} (0 no issue, 1 issues; every other code is a failure)")


def luacheck_version_line(binary: Path) -> str:
    """Return the first line of `luacheck --version`, or stop."""
    try:
        completed = subprocess.run([str(binary), "--version"], capture_output=True, text=True, check=False)
    except OSError as error:
        raise GateError(f"cannot start {binary}: {error}") from error
    if completed.returncode != 0:
        raise GateError(f"{binary} does not start (--version ends with {completed.returncode})")
    return completed.stdout.splitlines()[0].strip() if completed.stdout.splitlines() else ""


def install_luacheck(root: Path, luacheck_version: str, checksum: str) -> Path:
    """Return the luacheck binary of the pin, downloading it with the checksum when needed.

    The OSV-Scanner pattern of phase 120 (install_scanner): the binary is cached in
    build/tools/luacheck-<version>/ and a cached binary is verified again against the
    pin (its sha256 and its version line) before it is used.
    """
    home = root / "build" / "tools" / f"luacheck-{luacheck_version}"
    binary = home / "luacheck"
    if binary.exists():
        if sha256_file(binary) == checksum and luacheck_version_line(binary) == LUACHECK_VERSION_LINE.format(
            version=luacheck_version
        ):
            print(
                f"dead-code: luacheck {luacheck_version} is already installed in {home} "
                "(the sha256 of the binary is the pin)"
            )
            return binary
        print(
            "dead-code: WARNING: the cached luacheck does not match the pin; it is replaced by a new download.",
            file=sys.stderr,
        )
    tools = root / "build" / "tools"
    tools.mkdir(parents=True, exist_ok=True)
    url = LUACHECK_URL.format(version=luacheck_version)
    print(f"dead-code: download {url}")
    work = Path(tempfile.mkdtemp(prefix=".luacheck.", dir=tools))
    download_path = work / "luacheck"
    try:
        download(url, download_path)
        actual = sha256_file(download_path)
        if actual != checksum:
            raise GateError(
                f"sha256 of the luacheck download is {actual}, but LUACHECK_SHA256 in {VERSIONS_FILE} is "
                f"{checksum}. The download is deleted; luacheck did not start."
            )
        download_path.chmod(0o755)
        if home.exists():
            shutil.rmtree(home)
        home.mkdir(parents=True)
        shutil.move(str(download_path), str(binary))
        line = luacheck_version_line(binary)
        if line != LUACHECK_VERSION_LINE.format(version=luacheck_version):
            shutil.rmtree(home, ignore_errors=True)
            raise GateError(f"{binary} says '{line}', but LUACHECK_VERSION in {VERSIONS_FILE} is '{luacheck_version}'.")
    except OSError as error:
        # URLError is an OSError subclass; a plain OSError (a timeout, a failed copy)
        # during the download is the same operational failure (decision D31, review A2).
        raise GateError(f"the download of luacheck failed: {error} (the gate needs the network)") from error
    finally:
        shutil.rmtree(work, ignore_errors=True)
    print(f"dead-code: luacheck {luacheck_version} is in {home}")
    return binary


def run_lua(root: Path, versions: dict[str, str]) -> int:
    """Run luacheck over the repository. Return 0 or 1."""
    luacheck_version = version(versions, "LUACHECK_VERSION")
    checksum = version(versions, "LUACHECK_SHA256")
    if not EXACT_VERSION.fullmatch(luacheck_version):
        raise GateError(f"LUACHECK_VERSION is not an exact version: '{luacheck_version}'")
    if not SHA256_VALUE.fullmatch(checksum):
        raise GateError(f"LUACHECK_SHA256 is not a sha256 value (64 lower case hexadecimal characters): '{checksum}'")
    if platform.system() != "Linux" or platform.machine() != "x86_64":
        raise GateError(
            f"luacheck is pinned for Linux x86_64 only (LUACHECK_SHA256 is the checksum of the Linux "
            f"binary). This machine is {platform.system()} {platform.machine()}."
        )
    binary = install_luacheck(root, luacheck_version, checksum)
    print(f"dead-code: lua: luacheck {luacheck_version} (checksummed download) over {root}")
    # The gate runs luacheck at the root, so the .luacheckrc of the root applies (the
    # luacheck config convention: the config is discovered from the working directory).
    code = run([str(binary), "."], cwd=root)
    if code == 0:
        return EXIT_PASS
    if code == LUACHECK_FOUND:
        return EXIT_FAIL
    raise GateError(
        f"luacheck ended with exit code {code} (0 no warning, 1 warnings, 2 errors - a Lua syntax error; "
        "every other code is a failure)"
    )


# The per-pack tools, keyed by the language of detect_languages.
RUNNERS = {PYTHON: run_python, DOTNET: run_dotnet, JAVA: run_java, JS_TS: run_js_ts, LUA: run_lua}


def main(argv: list[str]) -> int:
    root = REPO_ROOT
    if argv[:1] == ["--root"] and len(argv) == 2:
        root = Path(argv[1]).resolve()
        if not root.is_dir():
            raise GateError(f"{root} is not a directory")
    elif argv:
        print("usage: dead_code.py [--root DIR]")
        return EXIT_ERROR

    languages = detect_languages(root)
    print(f"dead-code: languages at the root of {root}: {', '.join(languages) if languages else 'none'}")
    if not languages:
        print("dead-code: no language of a pack is detected; there is no dead code to find (the gate passes)")
        return EXIT_PASS
    if SQL in languages:
        print("dead-code: SQL: deferred - no viable tooling (informational; the gate never fails on SQL)")
    checks = [language for language in languages if language != SQL]
    if not checks:
        print("dead-code: RESULT: PASS. SQL is the only detection and it is deferred (no viable tooling).")
        return EXIT_PASS

    versions = read_versions(root / VERSIONS_FILE)
    failed: list[str] = []
    errors: list[str] = []
    for language in checks:
        try:
            code = RUNNERS[language](root, versions)
        except GateError as error:
            # Decision D31 (review fix G1): an operational error of one language does not
            # hide the findings of the other languages - the gate collects both and
            # reports them all before it stops.
            errors.append(f"{language}: {error}")
            continue
        if code == EXIT_FAIL:
            failed.append(language)
    for error in errors:
        print(f"dead-code: ERROR {error}", file=sys.stderr)
    if failed:
        print(
            f"dead-code: RESULT: STOP. dead code found in: {', '.join(failed)}. A finding is removed only "
            "through the per-pack configuration (the whitelist/suppression surfaces of the packs); the gate "
            "has no WARN mode."
        )
        if errors:
            print(
                "dead-code: the gate also cannot decide about some language(s) (the ERROR lines above name them); "
                "the STOP above reports the findings of the languages it could run."
            )
        return EXIT_FAIL
    if errors:
        raise GateError(
            f"the gate cannot decide about: {'; '.join(errors)} (no finding was found in the languages it could run)"
        )
    print(f"dead-code: RESULT: PASS. no dead code found ({', '.join(checks)} checked).")
    return EXIT_PASS


if __name__ == "__main__":
    main_wrapper(main)
