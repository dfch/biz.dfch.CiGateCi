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
The roe, PMD, knip and luacheck invocation tests carry skip markers for their toolchains
(the tools are not installed here)."""

import json
import os
import shutil
import socket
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


def pmd_installed() -> bool:
    """True when the pinned PMD is already in build/tools (the gate caches it there)."""
    pin = REPO_VERSIONS.get("PMD_VERSION", "")
    home = dead_code.REPO_ROOT / "build" / "tools" / f"pmd-{pin}"
    return (home / f"pmd-bin-{pin}" / "bin" / "pmd").is_file()


requires_java_pmd = pytest.mark.skipif(
    shutil.which("java") is None or not pmd_installed(),
    reason="java or the pinned PMD (build/tools/pmd-<version>) is not available (the gate downloads the archive)",
)


@requires_java_pmd
def test_java_pack_finds_and_suppresses_dead_code(tmp_path):
    pin = REPO_VERSIONS["PMD_VERSION"]
    root = tmp_path / "java-repo"
    root.mkdir()
    (root / "pom.xml").write_text(POM, encoding="utf-8")
    src = root / "src"
    src.mkdir()
    (src / "Dead.java").write_text(JAVA_DEAD, encoding="utf-8")
    # The gate caches PMD in build/tools; the test links the cache of this repository
    # (the skip marker guarantees it exists) instead of downloading the archive.
    tools = root / "build" / "tools"
    tools.mkdir(parents=True)
    os.symlink(dead_code.REPO_ROOT / "build" / "tools" / f"pmd-{pin}", tools / f"pmd-{pin}")
    write_versions_env(root, PMD_VERSION=pin, PMD_SHA256=REPO_VERSIONS["PMD_SHA256"])
    assert dead_code.main(["--root", str(root)]) == EXIT_FAIL
    # The suppression of the plan: the PMD suppression removes the finding.
    (src / "Dead.java").write_text(JAVA_SUPPRESSED, encoding="utf-8")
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


def knip_installed() -> bool:
    """True when knip is already in build/tools/knip (no install needed)."""
    return (dead_code.REPO_ROOT / "build" / "tools" / "knip" / "node_modules" / ".bin" / "knip").is_file()


requires_npm = pytest.mark.skipif(
    shutil.which("npm") is None or not (knip_installed() or host_reachable("registry.npmjs.org")),
    reason="npm (or the npm registry with the knip tool not installed) is not available",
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


def luacheck_installed() -> bool:
    """True when the pinned luacheck is already in build/tools (no download needed)."""
    pin = REPO_VERSIONS.get("LUACHECK_VERSION", "")
    return (dead_code.REPO_ROOT / "build" / "tools" / f"luacheck-{pin}" / "luacheck").is_file()


requires_luacheck = pytest.mark.skipif(
    not (luacheck_installed() or host_reachable("github.com")),
    reason="the luacheck binary is not installed and GitHub cannot be reached (the gate downloads it)",
)


@requires_luacheck
def test_lua_pack_finds_and_suppresses_dead_code(tmp_path):
    root = build_lua_repo(tmp_path, dead=True)
    assert dead_code.main(["--root", str(root)]) == EXIT_FAIL
    # The suppression of the plan: the .luacheckrc config removes the finding (W211 is
    # the luacheck code of the unused variable and of the unused function).
    (root / ".luacheckrc").write_text('ignore = { "211" }\n', encoding="utf-8")
    assert dead_code.main(["--root", str(root)]) == EXIT_PASS
