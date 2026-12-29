# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""dead-code: the language detection, the blocking semantics, the SQL deferral and the
per-pack suppression on fixture trees and runtime-built scratch repos
(feat-6-gate-improvement-1-2-0, tasks 130.100/130.110; ACC-003).

The detection, the SQL deferral and the pin-error tests run offline on the fixture trees
of tests/fixtures/dead-code/ and on runtime-built trees. The vulture run needs the pinned
tool: the tests that run it carry a uvx skip marker (like the translation-drift tests),
so the offline suite stays intact. The seeded-dead-code bad example is built at runtime
under the test tmp dir (the test_secret_scan.py scratch-repo pattern): the seeded dead
code is never a file of this repository - the repo's own dead-code gate would find it.
The PMD path runs offline through the download seam (decision D31, review fixes C1/C2:
the stub archive and the stub binary live in the test tmp tree, nothing is written into
the repository's build/). The knip and luacheck tests carry skip markers that reflect what
the gate ACTUALLY installs or requires (review fix C3): the npm packages and the
luacheck binary go into the build/tools/ of the --root scratch tree, so the markers ask
for the toolchain and the network, never for a repo-level cache."""

import hashlib
import io
import json
import platform
import shutil
import socket
import zipfile
from pathlib import Path

import pytest

from _lib import EXIT_ERROR, EXIT_FAIL, EXIT_PASS, GateError, repo_versions

import dead_code

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "dead-code"
REPO_VERSIONS = repo_versions()


def host_reachable(host: str, port: int = 443) -> bool:
    """True when host:port answers (the install of a tool needs the network)."""
    try:
        with socket.create_connection((host, port), timeout=3):
            return True
    except OSError:
        return False


def uvx_available() -> bool:
    """True when uvx is installed (the gate runs the pinned vulture via uvx)."""
    return shutil.which("uvx") is not None


requires_uvx = pytest.mark.skipif(
    not uvx_available(), reason="uvx is not installed (the gate runs the pinned vulture via uvx)"
)


def write_versions_env(root: Path, **pins: str) -> None:
    """Write the tools/versions.env of a scratch repo with the given pins."""
    (root / "tools").mkdir(parents=True, exist_ok=True)
    lines = "".join(f"{key}={value}\n" for key, value in pins.items())
    (root / "tools" / "versions.env").write_text(lines, encoding="utf-8")


# --- the python pack: the scratch repos of the good and bad examples -------------------

DEAD_PYTHON = "import os\n\n\ndef unused_function():\n    return 1\n\n\nclass UnusedClass:\n    pass\n"

LIVE_PYTHON = "def used_function():\n    return 1\n\n\nprint(used_function())\n"

WHITELIST_PYTHON = (
    "# The whitelist of the scratch repo: the bare references mark the names as used.\n"
    "os\n"
    "unused_function\n"
    "UnusedClass\n"
)


def build_python_repo(tmp_path: Path, *, dead: bool, whitelist: bool = False) -> Path:
    """Build a scratch python repo at runtime (the test_secret_scan.py scratch-repo pattern)."""
    root = tmp_path / "python-repo"
    root.mkdir(parents=True)
    (root / "pyproject.toml").write_text('[project]\nname = "scratch"\nversion = "0.1.0"\n', encoding="utf-8")
    write_versions_env(root, VULTURE_VERSION=REPO_VERSIONS["VULTURE_VERSION"])
    if dead:
        (root / "dead_module.py").write_text(DEAD_PYTHON, encoding="utf-8")
    else:
        (root / "live_module.py").write_text(LIVE_PYTHON, encoding="utf-8")
    if whitelist:
        whitelist_dir = root / "packs" / "python" / "deadcode-whitelist"
        whitelist_dir.mkdir(parents=True)
        (whitelist_dir / "whitelist.py").write_text(WHITELIST_PYTHON, encoding="utf-8")
    return root


def test_detect_languages_per_marker():
    assert dead_code.detect_languages(FIXTURES / "python-only") == ["python"]
    assert dead_code.detect_languages(FIXTURES / "dotnet-only") == ["dotnet"]
    assert dead_code.detect_languages(FIXTURES / "dotnet-sln-only") == ["dotnet"]
    assert dead_code.detect_languages(FIXTURES / "java-only") == ["java"]
    assert dead_code.detect_languages(FIXTURES / "java-gradle-only") == ["java"]
    assert dead_code.detect_languages(FIXTURES / "js-ts-only") == ["js-ts"]
    assert dead_code.detect_languages(FIXTURES / "lua-only") == ["lua"]
    assert dead_code.detect_languages(FIXTURES / "lua-rc-only") == ["lua"]
    assert dead_code.detect_languages(FIXTURES / "sql-only") == ["sql"]
    assert dead_code.detect_languages(FIXTURES / "no-markers") == []


def test_detect_languages_all_markers():
    assert dead_code.detect_languages(FIXTURES / "all-markers") == ["python", "dotnet", "java", "js-ts", "lua", "sql"]


def test_no_language_passes(capsys):
    assert dead_code.main(["--root", str(FIXTURES / "no-markers")]) == EXIT_PASS
    assert "no language of a pack is detected" in capsys.readouterr().out


def test_sql_is_deferred_and_never_fails(capsys):
    # The SQL deferral (the plan): an informational line, never a failure.
    assert dead_code.main(["--root", str(FIXTURES / "sql-only")]) == EXIT_PASS
    out = capsys.readouterr().out
    assert "SQL: deferred - no viable tooling" in out
    assert "RESULT: PASS" in out


def test_missing_versions_file_is_an_error(tmp_path):
    root = tmp_path / "root"
    shutil.copytree(FIXTURES / "python-only", root)
    with pytest.raises(GateError):
        dead_code.main(["--root", str(root)])


def test_missing_vulture_pin_is_an_error(tmp_path):
    root = tmp_path / "root"
    shutil.copytree(FIXTURES / "python-only", root)
    write_versions_env(root, PYTHON_VERSION=REPO_VERSIONS["PYTHON_VERSION"])
    with pytest.raises(GateError):
        dead_code.main(["--root", str(root)])


def test_usage():
    assert dead_code.main(["--bogus"]) == EXIT_ERROR


@requires_uvx
def test_clean_python_repo_passes(tmp_path):
    # The good example of the test-gates pattern.
    assert dead_code.main(["--root", str(build_python_repo(tmp_path, dead=False))]) == EXIT_PASS


@requires_uvx
def test_seeded_dead_code_fails(tmp_path, capfd):
    # The bad example of the test-gates pattern: the seeded dead code is found (exit 1,
    # blocking by default, no WARN mode).
    root = build_python_repo(tmp_path, dead=True)
    assert dead_code.main(["--root", str(root)]) == EXIT_FAIL
    out = capfd.readouterr().out
    assert "unused_function" in out
    assert "RESULT: STOP" in out


@requires_uvx
def test_whitelist_removes_the_findings(tmp_path):
    # The suppression of the plan (ACC-003): the per-pack whitelist removes the finding.
    root = build_python_repo(tmp_path, dead=True, whitelist=True)
    assert dead_code.main(["--root", str(root)]) == EXIT_PASS


@requires_uvx
def test_this_repository_passes():
    # ACC-003: the dead-code gate passes on this repository.
    assert dead_code.main(["--root", str(dead_code.REPO_ROOT)]) == EXIT_PASS


# --- the dotnet pack: roe from the dotnet tool manifest ---------------------------------

DOTNET_MANIFEST = {"version": 1, "isRoot": True, "tools": {"roe": {"version": "0.0.0", "commands": ["roe"]}}}

CSPROJ = """<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup>
    <OutputType>Exe</OutputType>
    <TargetFramework>net10.0</TargetFramework>
  </PropertyGroup>
</Project>
"""

CSHARP_DEAD = """namespace App;

public class Program
{
    public static void Main() => Used();

    private static void Used() => System.Console.WriteLine("used");

    private static void DeadCode() => System.Console.WriteLine("dead");
}
"""


def test_dotnet_without_the_tool_manifest_is_an_error(tmp_path):
    root = tmp_path / "root"
    shutil.copytree(FIXTURES / "dotnet-only", root)
    write_versions_env(root, ROE_VERSION=REPO_VERSIONS["ROE_VERSION"])
    with pytest.raises(GateError):
        dead_code.main(["--root", str(root)])


def test_dotnet_with_a_wrong_roe_pin_is_an_error(tmp_path):
    root = tmp_path / "root"
    shutil.copytree(FIXTURES / "dotnet-only", root)
    (root / ".config").mkdir()
    (root / ".config" / "dotnet-tools.json").write_text(json.dumps(DOTNET_MANIFEST), encoding="utf-8")
    write_versions_env(root, ROE_VERSION=REPO_VERSIONS["ROE_VERSION"])
    with pytest.raises(GateError):
        dead_code.main(["--root", str(root)])


requires_dotnet = pytest.mark.skipif(
    shutil.which("dotnet") is None or not host_reachable("api.nuget.org"),
    reason="dotnet or the NuGet gallery is not available (the gate runs roe from the dotnet tool manifest)",
)


@requires_dotnet
def test_dotnet_pack_finds_and_suppresses_dead_code(tmp_path):
    root = tmp_path / "dotnet-repo"
    root.mkdir()
    (root / "App.csproj").write_text(CSPROJ, encoding="utf-8")
    (root / "Program.cs").write_text(CSHARP_DEAD, encoding="utf-8")
    (root / ".config").mkdir()
    manifest = json.loads(json.dumps(DOTNET_MANIFEST))
    manifest["tools"]["roe"]["version"] = REPO_VERSIONS["ROE_VERSION"]
    (root / ".config" / "dotnet-tools.json").write_text(json.dumps(manifest), encoding="utf-8")
    write_versions_env(root, ROE_VERSION=REPO_VERSIONS["ROE_VERSION"])
    assert dead_code.main(["--root", str(root)]) == EXIT_FAIL
    # The suppression of the plan: the roe.json ignore globs remove the finding.
    (root / "roe.json").write_text('{"deadCode": {"ignore": ["Program.cs"]}}\n', encoding="utf-8")
    assert dead_code.main(["--root", str(root)]) == EXIT_PASS


# --- the java pack: PMD with the generated unusedcode ruleset ---------------------------

POM = """<project xmlns="http://maven.apache.org/POM/4.0.0">
  <modelVersion>4.0.0</modelVersion>
  <groupId>example</groupId>
  <artifactId>scratch</artifactId>
  <version>1.0.0</version>
</project>
"""

JAVA_DEAD = """public class Dead {

    private void unusedMethod() {
        System.out.println("dead");
    }
}
"""

JAVA_SUPPRESSED = """public class Dead {

    @SuppressWarnings("PMD.UnusedPrivateMethod")
    private void unusedMethod() {
        System.out.println("dead");
    }
}
"""


def test_java_without_the_pmd_pin_is_an_error(tmp_path):
    root = tmp_path / "root"
    shutil.copytree(FIXTURES / "java-only", root)
    write_versions_env(root, PMD_SHA256="a" * 64)
    with pytest.raises(GateError):
        dead_code.main(["--root", str(root)])


def test_java_without_java_is_an_error(tmp_path, monkeypatch):
    root = tmp_path / "root"
    shutil.copytree(FIXTURES / "java-only", root)
    write_versions_env(
        root,
        PMD_VERSION=REPO_VERSIONS["PMD_VERSION"],
        PMD_SHA256=REPO_VERSIONS["PMD_SHA256"],
    )
    original_which = shutil.which
    monkeypatch.setattr(dead_code.shutil, "which", lambda name: None if name == "java" else original_which(name))
    with pytest.raises(GateError):
        dead_code.main(["--root", str(root)])


# --- the java pack: PMD with the generated unusedcode ruleset (the offline seam) -----------
#
# The PMD path runs offline through the download seam (decision D31, review fixes C1/C2):
# the tests replace dead_code.download with a fixture archive that carries a stub of the
# PMD binary (a bash script - the JVM of the machine is never needed for the stub, only
# the java precheck of the gate). The real PMD archive (117 MB) is never downloaded by the
# suite (the D24(h) rule); the real path was verified manually at the phase boundary. The
# stub answers --version with the fixture version line and `check` with the fixture
# violation contract: a .java file under the scanned directory that carries `unusedMethod`
# without the @SuppressWarnings("PMD.UnusedPrivateMethod") annotation is a violation
# (exit 4, the PMD code of `pmd check`).

PMD_PIN = "7.31.0"

PMD_STUB = """#!/usr/bin/env bash
# The stub of PMD for the dead-code tests (decision D31): --version answers the fixture
# version line; `check` scans the -d directory for the fixture violation contract.
if [[ "$1" == "--version" ]]; then
  echo "__VERSION_LINE__"
  exit 0
fi
dir="."
args=("$@")
for ((i = 0; i < ${#args[@]}; i++)); do
  if [[ "${args[$i]}" == "-d" ]]; then dir="${args[$((i + 1))]}"; fi
done
found=0
while IFS= read -r file; do
  if grep -q "unusedMethod" "$file" && ! grep -q 'SuppressWarnings("PMD.UnusedPrivateMethod")' "$file"; then
    echo "$file:1: UnusedPrivateMethod: Avoid unused private methods such as 'unusedMethod()' (stub)"
    found=1
  fi
done < <(find "$dir" -name '*.java' 2>/dev/null)
if [[ $found -eq 1 ]]; then exit 4; fi
exit 0
"""


def pmd_content(version_line: str | None = None) -> bytes:
    """The fixture PMD archive: the stub binary at pmd-bin-<pin>/bin/pmd.

    version_line overrides the line the stub answers with --version (the wrong-version
    test); None answers the pinned version line (PMD_VERSION_PREFIX).
    """
    line = version_line if version_line is not None else f"PMD {PMD_PIN} (stub)"
    stub = PMD_STUB.replace("__VERSION_LINE__", line)
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr(f"pmd-bin-{PMD_PIN}/bin/pmd", stub)
    return buffer.getvalue()


def java_pmd_repo(tmp_path: Path, *, checksum: str | None = None) -> Path:
    """A scratch java repo (the POM fixture + the dead-code source) with the PMD pins.

    The checksum defaults to the sha256 of the fixture archive (the download seam writes
    it), so the happy path runs the real verification.
    """
    root = tmp_path / "java-repo"
    root.mkdir()
    (root / "pom.xml").write_text(POM, encoding="utf-8")
    src = root / "src"
    src.mkdir()
    (src / "Dead.java").write_text(JAVA_DEAD, encoding="utf-8")
    write_versions_env(root, PMD_VERSION=PMD_PIN, PMD_SHA256=checksum or hashlib.sha256(pmd_content()).hexdigest())
    return root


def fake_download(content: bytes, *, error: Exception | None = None) -> object:
    """A download stub: it writes `content` to the destination, or raises `error`."""

    def download(url: str, destination: Path) -> None:
        if error is not None:
            raise error
        destination.write_bytes(content)

    return download


requires_java_for_pmd = pytest.mark.skipif(
    shutil.which("java") is None,
    reason="java is not installed (the gate's PMD path prechecks it; the stub itself is bash)",
)


@requires_java_for_pmd
def test_pmd_download_with_wrong_checksum_is_an_error(tmp_path, monkeypatch):
    # C2: the fail-closed branch of the checksummed download - a wrong checksum stops.
    root = java_pmd_repo(tmp_path)
    monkeypatch.setattr(dead_code, "download", fake_download(b"not the archive"))
    with pytest.raises(GateError, match="sha256 of the PMD download"):
        dead_code.main(["--root", str(root)])


@requires_java_for_pmd
def test_pmd_download_with_wrong_version_line_is_an_error(tmp_path, monkeypatch):
    # C2: the binary of another version stops the gate and the failed install leaves no cache.
    content = pmd_content(version_line="PMD 6.0.0 (wrong)")
    root = java_pmd_repo(tmp_path, checksum=hashlib.sha256(content).hexdigest())
    monkeypatch.setattr(dead_code, "download", fake_download(content))
    with pytest.raises(GateError, match="says 'PMD 6.0.0"):
        dead_code.main(["--root", str(root)])
    assert not dead_code.pmd_home(root, PMD_PIN).exists()


@requires_java_for_pmd
def test_pmd_download_oserror_is_an_error(tmp_path, monkeypatch):
    # A2: a plain OSError during the download (a timeout, a failed copy) is the same
    # operational failure as a URLError - a GateError, never a traceback.
    root = java_pmd_repo(tmp_path)
    monkeypatch.setattr(dead_code, "download", fake_download(b"", error=OSError("Network is unreachable")))
    with pytest.raises(GateError, match="the download of PMD failed"):
        dead_code.main(["--root", str(root)])


@requires_java_for_pmd
def test_pmd_stale_cache_is_replaced_by_a_new_download(tmp_path, monkeypatch):
    # C2: a stale cache entry (a wrong archive) is replaced by the new download.
    root = java_pmd_repo(tmp_path)
    home = dead_code.pmd_home(root, PMD_PIN)
    home.mkdir(parents=True)
    (home / f"pmd-dist-{PMD_PIN}-bin.zip").write_bytes(b"junk")
    extracted = home / f"pmd-bin-{PMD_PIN}" / "bin"
    extracted.mkdir(parents=True)
    (extracted / "pmd").write_text("#!/usr/bin/env bash\nexit 0\n", encoding="utf-8")
    (extracted / "pmd").chmod(0o755)
    content = pmd_content()
    monkeypatch.setattr(dead_code, "download", fake_download(content))
    assert dead_code.main(["--root", str(root)]) == EXIT_FAIL  # the fresh stub finds the dead code
    assert dead_code.sha256_file(home / f"pmd-dist-{PMD_PIN}-bin.zip") == hashlib.sha256(content).hexdigest()


@requires_java_for_pmd
def test_pmd_cache_reuse_verifies_the_version_line(tmp_path, monkeypatch):
    # The review nit C1: a cached archive with the pinned checksum but a binary of another
    # version does NOT reuse - the version-line check on reuse replaces it (the luacheck/
    # OSV pattern).
    root = java_pmd_repo(tmp_path)
    home = dead_code.pmd_home(root, PMD_PIN)
    home.mkdir(parents=True)
    (home / f"pmd-dist-{PMD_PIN}-bin.zip").write_bytes(pmd_content())
    extracted = home / f"pmd-bin-{PMD_PIN}" / "bin"
    extracted.mkdir(parents=True)
    (extracted / "pmd").write_text("#!/usr/bin/env bash\necho 'PMD 6.0.0 (wrong)'\n", encoding="utf-8")
    (extracted / "pmd").chmod(0o755)
    monkeypatch.setattr(dead_code, "download", fake_download(pmd_content()))
    assert dead_code.main(["--root", str(root)]) == EXIT_FAIL  # the fresh stub is used


@requires_java_for_pmd
def test_pmd_reuse_of_the_pinned_cache_needs_no_download(tmp_path, monkeypatch):
    # The reuse happy path: the pinned archive AND the pinned version line -> no download.
    root = java_pmd_repo(tmp_path)
    home = dead_code.pmd_home(root, PMD_PIN)
    content = pmd_content()
    home.mkdir(parents=True)
    (home / f"pmd-dist-{PMD_PIN}-bin.zip").write_bytes(content)
    with zipfile.ZipFile(io.BytesIO(content)) as archive:
        archive.extractall(home)
    (home / f"pmd-bin-{PMD_PIN}" / "bin" / "pmd").chmod(0o755)

    def no_download(url: str, destination: Path) -> None:
        raise AssertionError("the download must not run when the cache is the pin")

    monkeypatch.setattr(dead_code, "download", no_download)
    assert dead_code.main(["--root", str(root)]) == EXIT_FAIL


@requires_java_for_pmd
def test_pmd_finds_and_suppresses_dead_code(tmp_path, monkeypatch):
    # The java pack of the test-gates pattern, offline (the C1 seam): the exit-4 mapping
    # of `pmd check` is a finding (exit 1); the @SuppressWarnings suppression removes it;
    # the generated unusedcode ruleset carries the Unused* rules of PMD 7.
    root = java_pmd_repo(tmp_path)
    monkeypatch.setattr(dead_code, "download", fake_download(pmd_content()))
    assert dead_code.main(["--root", str(root)]) == EXIT_FAIL
    ruleset = dead_code.pmd_home(root, PMD_PIN) / "unusedcode.xml"
    text = ruleset.read_text(encoding="utf-8")
    assert "UnusedPrivateMethod" in text
    assert "category/java/bestpractices.xml" in text
    # The suppression of the plan: the PMD suppression removes the finding.
    (root / "src" / "Dead.java").write_text(JAVA_SUPPRESSED, encoding="utf-8")
    assert dead_code.main(["--root", str(root)]) == EXIT_PASS


# --- the js-ts pack: knip, the pinned npm package ---------------------------------------

PACKAGE_JSON = '{\n  "name": "scratch",\n  "version": "1.0.0",\n  "type": "module"\n}\n'

JS_INDEX = 'import { used } from "./lib.js";\n\nconsole.log(used());\n'

JS_LIB_LIVE = 'export function used() {\n  return "used";\n}\n'

JS_LIB_DEAD = JS_LIB_LIVE + '\nexport function deadExport() {\n  return "dead";\n}\n'


def build_js_repo(tmp_path: Path, *, dead: bool) -> Path:
    """Build a scratch js-ts repo at runtime."""
    root = tmp_path / "js-repo"
    root.mkdir(parents=True)
    (root / "package.json").write_text(PACKAGE_JSON, encoding="utf-8")
    (root / "index.js").write_text(JS_INDEX, encoding="utf-8")
    (root / "lib.js").write_text(JS_LIB_DEAD if dead else JS_LIB_LIVE, encoding="utf-8")
    write_versions_env(root, KNIP_VERSION=REPO_VERSIONS["KNIP_VERSION"])
    return root


# The C3 rule (review fix): a marker reflects what the gate ACTUALLY installs or requires.
# The dead-code gate installs knip into the build/tools/ of the --root scratch tree, never
# into the repository's build/tools/ - the repo-level cache does not serve the --root seam,
# so the marker asks only for npm and the registry (the install needs both).
requires_npm = pytest.mark.skipif(
    shutil.which("npm") is None or not host_reachable("registry.npmjs.org"),
    reason="npm or the npm registry is not available (the gate installs the knip package into the scratch root)",
)


@requires_npm
def test_js_ts_pack_finds_and_suppresses_dead_code(tmp_path):
    root = build_js_repo(tmp_path, dead=True)
    assert dead_code.main(["--root", str(root)]) == EXIT_FAIL
    # The suppression of the plan: the knip.json ignores remove the finding.
    (root / "knip.json").write_text('{"ignore": ["lib.js"]}\n', encoding="utf-8")
    assert dead_code.main(["--root", str(root)]) == EXIT_PASS


# --- the lua pack: luacheck, the checksummed download -----------------------------------

LUA_DEAD = 'local unused = 1\n\nlocal function deadFunction()\n  return 2\nend\n\nprint("hello")\n'

LUA_LIVE = 'local function greet(name)\n  return "hello " .. name\nend\n\nprint(greet("world"))\n'


def build_lua_repo(tmp_path: Path, *, dead: bool) -> Path:
    """Build a scratch lua repo at runtime."""
    root = tmp_path / "lua-repo"
    root.mkdir(parents=True)
    (root / "app.lua").write_text(LUA_DEAD if dead else LUA_LIVE, encoding="utf-8")
    write_versions_env(
        root,
        LUACHECK_VERSION=REPO_VERSIONS["LUACHECK_VERSION"],
        LUACHECK_SHA256=REPO_VERSIONS["LUACHECK_SHA256"],
    )
    return root


# The C3 rule (review fix): the luacheck pin is for Linux x86_64 only (the gate stops
# on another platform) and the gate downloads the binary from GitHub into the build/tools/
# of the --root scratch tree - the repo-level cache does not serve the --root seam, so the
# marker asks for the platform and the network, never for a repo cache.
requires_luacheck = pytest.mark.skipif(
    platform.system() != "Linux" or platform.machine() != "x86_64" or not host_reachable("github.com"),
    reason="the luacheck pin is for Linux x86_64 and GitHub cannot be reached (the gate downloads the binary "
    "into the scratch root)",
)


@requires_luacheck
def test_lua_pack_finds_and_suppresses_dead_code(tmp_path):
    root = build_lua_repo(tmp_path, dead=True)
    assert dead_code.main(["--root", str(root)]) == EXIT_FAIL
    # The suppression of the plan: the .luacheckrc config removes the finding (W211 is
    # the luacheck code of the unused variable and of the unused function).
    (root / ".luacheckrc").write_text('ignore = { "211" }\n', encoding="utf-8")
    assert dead_code.main(["--root", str(root)]) == EXIT_PASS


# --- the fail-closed branches of the luacheck install (the C2 seam, offline) ---------------
#
# install_luacheck carries no platform check of its own (the check is in run_lua), so the
# install tests run on every machine through the download seam; the checksum and the
# version line of the pin are the ones of the test (self-consistent literals).

LUACHECK_STUB = """#!/usr/bin/env bash
if [[ "$1" == "--version" ]]; then
  echo "__VERSION_LINE__"
  exit 0
fi
exit 0
"""


def luacheck_content(version_line: str | None = None) -> bytes:
    """The fixture luacheck binary: it answers --version with the version line."""
    line = version_line if version_line is not None else "Luacheck: 1.2.0"
    return LUACHECK_STUB.replace("__VERSION_LINE__", line).encode("utf-8")


def test_luacheck_download_with_wrong_checksum_is_an_error(tmp_path, monkeypatch):
    # C2: the fail-closed branch of the checksummed download - a wrong checksum stops.
    root = tmp_path / "root"
    root.mkdir()
    monkeypatch.setattr(dead_code, "download", fake_download(b"not the binary"))
    with pytest.raises(GateError, match="sha256 of the luacheck download"):
        dead_code.install_luacheck(root, "1.2.0", hashlib.sha256(b"the pin").hexdigest())


def test_luacheck_download_with_wrong_version_line_is_an_error(tmp_path, monkeypatch):
    # C2: the binary of another version stops the gate and the failed install leaves no cache.
    root = tmp_path / "root"
    root.mkdir()
    content = luacheck_content(version_line="Luacheck: 9.9.9 (wrong)")
    monkeypatch.setattr(dead_code, "download", fake_download(content))
    with pytest.raises(GateError, match="says 'Luacheck: 9.9.9"):
        dead_code.install_luacheck(root, "1.2.0", hashlib.sha256(content).hexdigest())
    assert not (root / "build" / "tools" / "luacheck-1.2.0").exists()


def test_luacheck_download_oserror_is_an_error(tmp_path, monkeypatch):
    # A2: a plain OSError during the download is the same operational failure (GateError).
    root = tmp_path / "root"
    root.mkdir()
    monkeypatch.setattr(dead_code, "download", fake_download(b"", error=OSError("Network is unreachable")))
    with pytest.raises(GateError, match="the download of luacheck failed"):
        dead_code.install_luacheck(root, "1.2.0", "a" * 64)


def test_luacheck_stale_cache_is_replaced_by_a_new_download(tmp_path, monkeypatch):
    # C2: a stale cache entry (a binary of another checksum) is replaced.
    root = tmp_path / "root"
    root.mkdir()
    home = root / "build" / "tools" / "luacheck-1.2.0"
    home.mkdir(parents=True)
    stale = home / "luacheck"
    stale.write_text("#!/usr/bin/env bash\nexit 0\n", encoding="utf-8")
    stale.chmod(0o755)
    content = luacheck_content()
    monkeypatch.setattr(dead_code, "download", fake_download(content))
    binary = dead_code.install_luacheck(root, "1.2.0", hashlib.sha256(content).hexdigest())
    assert binary.is_file()
    assert dead_code.sha256_file(binary) == hashlib.sha256(content).hexdigest()


def test_luacheck_reuse_of_the_pinned_binary_needs_no_download(tmp_path, monkeypatch):
    # The reuse happy path: the pinned sha256 AND the pinned version line -> no download.
    root = tmp_path / "root"
    root.mkdir()
    content = luacheck_content()
    home = root / "build" / "tools" / "luacheck-1.2.0"
    home.mkdir(parents=True)
    binary = home / "luacheck"
    binary.write_bytes(content)
    binary.chmod(0o755)

    def no_download(url: str, destination: Path) -> None:
        raise AssertionError("the download must not run when the cache is the pin")

    monkeypatch.setattr(dead_code, "download", no_download)
    assert dead_code.install_luacheck(root, "1.2.0", hashlib.sha256(content).hexdigest()) == binary


# --- the collection of findings and operational errors (the G1 fix, offline) ---------------


def test_findings_are_collected_before_an_operational_error_stops_the_gate(tmp_path, monkeypatch, capsys):
    # G1 (decision D31): a python finding is not hidden when the java run then reports an
    # operational error; both are reported and the gate stops with the finding (exit 1).
    root = tmp_path / "multi-repo"
    root.mkdir()
    (root / "pyproject.toml").write_text('[project]\nname = "scratch"\nversion = "0.1.0"\n', encoding="utf-8")
    (root / "pom.xml").write_text(POM, encoding="utf-8")
    write_versions_env(root, VULTURE_VERSION=REPO_VERSIONS["VULTURE_VERSION"], PMD_VERSION="not-a-version")
    monkeypatch.setitem(dead_code.RUNNERS, dead_code.PYTHON, lambda root, versions: EXIT_FAIL)
    assert dead_code.main(["--root", str(root)]) == EXIT_FAIL
    captured = capsys.readouterr()
    assert "dead code found in: python" in captured.out
    assert "ERROR java:" in captured.err


def test_an_operational_error_without_findings_is_an_error_of_its_own(tmp_path, monkeypatch):
    # A run without findings but with an operational error: the gate cannot decide (exit 2).
    root = build_python_repo(tmp_path, dead=False)

    def broken(repo: Path, versions: dict[str, str]) -> int:
        raise GateError("the tool could not run")

    monkeypatch.setitem(dead_code.RUNNERS, dead_code.PYTHON, broken)
    with pytest.raises(GateError, match="the gate cannot decide"):
        dead_code.main(["--root", str(root)])
