# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""The per-pack build, format and test gates (feat-6-gate-improvement-1-2-0, task 140.120;
ACC-007): the detection per pack, the vacuous pass (this repository carries python only),
the invocation wiring on fixture trees and fake tool stubs, and the real dotnet and Maven
invocations behind toolchain skip markers.

The dotnet, java and js-ts invocation tests run here: dotnet and the NuGet gallery are
available, java, the Maven Wrapper and Maven Central are available. The js-ts invocation
tests carry only the fake-pnpm wiring: pnpm is not installed on this machine (the phase
130 pattern: report what ran; the js-ts wiring - the frozen install, the format:check
script, the vitest run - is tested with a fake pnpm that logs its arguments)."""

import json
import os
import re
import shutil
import socket
import subprocess
from pathlib import Path

import pytest

from _lib import EXIT_ERROR, EXIT_FAIL, EXIT_PASS, GateError

import build_dotnet
import build_java
import build_js_ts
import format_dotnet
import format_java
import format_js_ts
import test_dotnet
import test_java
import test_js_ts

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "pack-gates"
DOTNET_GATES = [format_dotnet, build_dotnet, test_dotnet]
JAVA_GATES = [format_java, build_java, test_java]
JS_TS_GATES = [format_js_ts, build_js_ts, test_js_ts]
ALL_GATES = [*DOTNET_GATES, *JAVA_GATES, *JS_TS_GATES]


def host_reachable(host: str, port: int = 443) -> bool:
    """True when host:port answers (the toolchain install needs the network)."""
    try:
        with socket.create_connection((host, port), timeout=3):
            return True
    except OSError:
        return False


# --- the detection (the dead-code markers of the pack) ------------------------------------


@pytest.mark.parametrize("module", DOTNET_GATES)
def test_dotnet_detection(module):
    # The solutions win over the projects; the projects are the anchors without a solution.
    assert [p.name for p in module.anchors(FIXTURES / "dotnet-csproj")] == ["App.csproj"]
    assert [p.name for p in module.anchors(FIXTURES / "dotnet-sln")] == ["Scratch.sln"]
    assert [p.name for p in module.anchors(FIXTURES / "dotnet-slnx")] == ["Scratch.slnx"]
    assert [p.name for p in module.anchors(FIXTURES / "dotnet-both")] == ["Scratch.sln"]
    assert module.anchors(FIXTURES / "no-markers") == []


@pytest.mark.parametrize("module", JAVA_GATES)
def test_java_detection(module):
    assert module.build_anchor(FIXTURES / "java-pom") == "maven"
    assert module.build_anchor(FIXTURES / "java-gradle") == "gradle"
    assert module.build_anchor(FIXTURES / "no-markers") is None


@pytest.mark.parametrize("module", JS_TS_GATES)
def test_js_ts_detection(module):
    assert module.project(FIXTURES / "js-ts-package") is True
    assert module.project(FIXTURES / "no-markers") is False


# --- the vacuous pass and the usage (offline, no toolchain) -------------------------------


@pytest.mark.parametrize("module", ALL_GATES)
def test_no_projects_passes(module, capsys: pytest.CaptureFixture[str]):
    # The dead-code "no language" pattern: this repository carries python only.
    assert module.main(["--root", str(FIXTURES / "no-markers")]) == EXIT_PASS
    assert "the gate passes" in capsys.readouterr().out


@pytest.mark.parametrize("module", ALL_GATES)
def test_usage(module):
    assert module.main(["--bogus"]) == EXIT_ERROR


@pytest.mark.parametrize("module", JAVA_GATES)
def test_java_gradle_only_is_an_error(module, tmp_path):
    # The java pack documents the Maven Wrapper; a Gradle-only repository stops (exit 2).
    root = tmp_path / "gradle-repo"
    shutil.copytree(FIXTURES / "java-gradle", root)
    with pytest.raises(GateError, match="Gradle marker"):
        module.main(["--root", str(root)])


@pytest.mark.parametrize("module", JAVA_GATES)
def test_java_without_wrapper_is_an_error(module, tmp_path):
    root = tmp_path / "maven-repo"
    shutil.copytree(FIXTURES / "java-pom", root)
    with pytest.raises(GateError, match="Maven Wrapper"):
        module.main(["--root", str(root)])


@pytest.mark.parametrize("module", DOTNET_GATES)
def test_dotnet_without_dotnet_is_an_error(module, tmp_path, monkeypatch):
    root = tmp_path / "dotnet-repo"
    shutil.copytree(FIXTURES / "dotnet-csproj", root)
    original_which = shutil.which
    monkeypatch.setattr(module.shutil, "which", lambda name: None if name == "dotnet" else original_which(name))
    with pytest.raises(GateError, match="dotnet is not installed"):
        module.main(["--root", str(root)])


# --- the java invocation wiring: a fake Maven Wrapper that logs its arguments --------------


def fake_mvnw(root: Path, log: Path, code: int = 0, output: str = "") -> None:
    """Write a fake ./mvnw that logs its arguments to `log`, prints `output` and exits with `code`.

    The output parameter carries the classification evidence of decision D31: a violation
    output makes a non-zero result a finding (exit 1), an operational output (or no output)
    makes it a GateError (exit 2). The output travels through a file (the script cats it),
    so quotes and backslashes in the fixture output are never a shell-quoting problem.
    """
    script = root / "mvnw"
    echo = ""
    if output:
        evidence = root / "mvnw-output.txt"
        evidence.write_text(output, encoding="utf-8")
        echo = f"[[ -f {evidence} ]] && cat {evidence}\n"
    script.write_text(f"#!/usr/bin/env bash\nprintf '%s\\n' \"$*\" >> {log}\n{echo}exit {code}\n", encoding="utf-8")
    script.chmod(0o755)


SPOTLESS_POM_PLUGIN = """  <build>
    <plugins>
      <plugin>
        <groupId>com.diffplug.spotless</groupId>
        <artifactId>spotless-maven-plugin</artifactId>
        <version>2.44.5</version>
      </plugin>
    </plugins>
  </build>
"""

# The full spotless wiring of the java pack (the reference formatter googleJavaFormat):
# without the <configuration> the check has nothing to format and passes trivially.
# The google-java-format version is pinned (decision D30): gjf 1.x calls
# com.sun.tools.javac.util.Log$DeferredDiagnosticHandler.getDiagnostics() with the Queue
# return type of the JDK 21 javac and fails with a NoSuchMethodError on the JDK 22+ javac
# (the return type became List - the CI runner's JDK is in that family); gjf 2.0.0 runs on
# both families, verified on JDK 21 and JDK 25 with spotless 2.44.5.
SPOTLESS_POM_FULL = """  <build>
    <plugins>
      <plugin>
        <groupId>com.diffplug.spotless</groupId>
        <artifactId>spotless-maven-plugin</artifactId>
        <version>2.44.5</version>
        <configuration>
          <java>
            <includes>
              <include>src/main/java/**/*.java</include>
            </includes>
            <googleJavaFormat>
              <version>2.0.0</version>
            </googleJavaFormat>
          </java>
        </configuration>
      </plugin>
    </plugins>
  </build>
"""


def with_spotless(root: Path, mode: str) -> None:
    """Add the spotless plugin to the pom of a scratch repo: 'minimal' (the pre-check) or 'full'."""
    plugin = {"minimal": SPOTLESS_POM_PLUGIN, "full": SPOTLESS_POM_FULL}[mode]
    pom = (root / "pom.xml").read_text(encoding="utf-8")
    (root / "pom.xml").write_text(pom.replace("</project>", plugin + "</project>\n"), encoding="utf-8")


def maven_repo(tmp_path: Path, *, spotless: str = "") -> Path:
    """A scratch Maven repo (the java-pom fixture) with the fake wrapper."""
    root = tmp_path / "java-repo"
    shutil.copytree(FIXTURES / "java-pom", root)
    if spotless:
        with_spotless(root, spotless)
    return root


def test_format_java_without_spotless_is_an_error(tmp_path):
    # The roe-manifest precedent: a missing tooling pin is an operational error, not a pass.
    root = maven_repo(tmp_path)
    fake_mvnw(root, tmp_path / "mvnw.log")
    with pytest.raises(GateError, match="spotless"):
        format_java.main(["--root", str(root)])


def test_format_java_passes_and_calls_spotless(tmp_path):
    root = maven_repo(tmp_path, spotless="minimal")
    log = tmp_path / "mvnw.log"
    fake_mvnw(root, log)
    assert format_java.main(["--root", str(root)]) == EXIT_PASS
    assert "--batch-mode" in log.read_text(encoding="utf-8")
    assert "spotless:check" in log.read_text(encoding="utf-8")


def test_format_java_fails_when_the_check_fails(tmp_path):
    # The violation class of the classification (decision D31): the Spotless violation
    # output is a finding (exit 1).
    root = maven_repo(tmp_path, spotless="minimal")
    log = tmp_path / "mvnw.log"
    fake_mvnw(root, log, code=1, output="[ERROR] The following files had format violations:\n[ERROR]     src/A.java\n")
    assert format_java.main(["--root", str(root)]) == EXIT_FAIL
    assert "spotless:check" in log.read_text(encoding="utf-8")


def test_format_java_operational_failure_is_an_error(tmp_path):
    # The operational class of the classification (decision D31): a formatter execution
    # error (the D30 NoSuchMethodError class) is a GateError (exit 2), not a finding.
    root = maven_repo(tmp_path, spotless="minimal")
    fake_mvnw(
        root,
        tmp_path / "mvnw.log",
        code=1,
        output="[ERROR] Failed to execute goal ...:check: java.lang.NoSuchMethodError: com.example.Missing.m()\n",
    )
    with pytest.raises(GateError, match="failed to run"):
        format_java.main(["--root", str(root)])


def test_format_java_unknown_failure_is_an_error(tmp_path):
    # A non-zero result without any marker is operational: the gate cannot decide (D31).
    root = maven_repo(tmp_path, spotless="minimal")
    fake_mvnw(root, tmp_path / "mvnw.log", code=1)
    with pytest.raises(GateError, match="failed to run"):
        format_java.main(["--root", str(root)])


def test_build_java_passes_and_packages(tmp_path):
    root = maven_repo(tmp_path)
    log = tmp_path / "mvnw.log"
    fake_mvnw(root, log)
    assert build_java.main(["--root", str(root)]) == EXIT_PASS
    args = log.read_text(encoding="utf-8")
    assert "package" in args
    assert "-Dmaven.compiler.failOnWarning=true" in args
    assert "-DskipTests" in args


def test_build_java_fails_when_the_build_fails(tmp_path):
    # The violation class (decision D31): a compile error is a finding (exit 1).
    root = maven_repo(tmp_path)
    fake_mvnw(
        root, tmp_path / "mvnw.log", code=1, output="[ERROR] COMPILATION ERROR :\n[ERROR] /src/A.java:[1,1] err\n"
    )
    assert build_java.main(["--root", str(root)]) == EXIT_FAIL


def test_build_java_operational_failure_is_an_error(tmp_path):
    # The operational class (decision D31): dependency resolution failed to run (exit 2).
    root = maven_repo(tmp_path)
    fake_mvnw(
        root,
        tmp_path / "mvnw.log",
        code=1,
        output="[ERROR] Failed to execute goal on project marker: Could not resolve dependencies for project\n",
    )
    with pytest.raises(GateError, match="failed to run"):
        build_java.main(["--root", str(root)])


def test_test_java_passes_and_runs_the_tests(tmp_path):
    root = maven_repo(tmp_path)
    log = tmp_path / "mvnw.log"
    fake_mvnw(root, log)
    assert test_java.main(["--root", str(root)]) == EXIT_PASS
    assert "test" in log.read_text(encoding="utf-8")


def test_test_java_fails_when_a_test_fails(tmp_path):
    # The violation class (decision D31): the surefire failure output is a finding (exit 1).
    root = maven_repo(tmp_path)
    fake_mvnw(
        root,
        tmp_path / "mvnw.log",
        code=1,
        output="[ERROR] Tests run: 1, Failures: 1, Errors: 0, Skipped: 0\n[ERROR] There are test failures.\n",
    )
    assert test_java.main(["--root", str(root)]) == EXIT_FAIL


def test_test_java_operational_failure_is_an_error(tmp_path):
    # The operational class (decision D31): the wrapper could not start Maven (exit 2).
    root = maven_repo(tmp_path)
    fake_mvnw(
        root,
        tmp_path / "mvnw.log",
        code=1,
        output="Error: Could not find or load main class org.apache.maven.wrapper.MavenWrapperMain\n",
    )
    with pytest.raises(GateError, match="failed to run"):
        test_java.main(["--root", str(root)])


# --- the js-ts invocation wiring: a fake pnpm on the PATH that logs its arguments ----------


def fake_pnpm(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, log: Path, *, fail_when: str = "", code: int = 1
) -> None:
    """Put a fake pnpm on the PATH: it logs its arguments and fails for `fail_when`."""
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir(exist_ok=True)
    tool = bin_dir / "pnpm"
    fail_case = f'case "$*" in *"{fail_when}"*) exit {code};; esac\n' if fail_when else ""
    tool.write_text(
        f"#!/usr/bin/env bash\nprintf '%s\\n' \"$*\" >> {log}\n{fail_case}exit 0\n",
        encoding="utf-8",
    )
    tool.chmod(0o755)
    monkeypatch.setenv("PATH", f"{bin_dir}{os.pathsep}{os.environ['PATH']}")


def js_repo(tmp_path: Path, *, scripts: dict[str, str] | None = None, vitest: bool = False, lock: bool = True) -> Path:
    """A scratch js-ts repo (the js-ts-package fixture) with the given wiring."""
    root = tmp_path / "js-repo"
    shutil.copytree(FIXTURES / "js-ts-package", root)
    package = json.loads((root / "package.json").read_text(encoding="utf-8"))
    if scripts is not None:
        package["scripts"] = scripts
    if vitest:
        package["devDependencies"] = {"vitest": "5.1.0"}
    (root / "package.json").write_text(json.dumps(package, indent=2) + "\n", encoding="utf-8")
    if lock:
        (root / "pnpm-lock.yaml").write_text("lockfileVersion: '9.0'\nimporters:\n  .: {}\n", encoding="utf-8")
    return root


@pytest.mark.parametrize("module", JS_TS_GATES)
def test_js_ts_without_pnpm_is_an_error(module, tmp_path, monkeypatch):
    root = js_repo(tmp_path)
    original_which = shutil.which
    monkeypatch.setattr(module.shutil, "which", lambda name: None if name == "pnpm" else original_which(name))
    with pytest.raises(GateError, match="pnpm is not installed"):
        module.main(["--root", str(root)])


@pytest.mark.parametrize("module", JS_TS_GATES)
def test_js_ts_without_lock_file_is_an_error(module, tmp_path, monkeypatch):
    root = js_repo(tmp_path, lock=False)
    fake_pnpm(monkeypatch, tmp_path, tmp_path / "pnpm.log")
    with pytest.raises(GateError, match="pnpm-lock.yaml"):
        module.main(["--root", str(root)])


def test_format_js_ts_without_the_script_is_an_error(tmp_path, monkeypatch):
    root = js_repo(tmp_path)
    fake_pnpm(monkeypatch, tmp_path, tmp_path / "pnpm.log")
    with pytest.raises(GateError, match="format:check"):
        format_js_ts.main(["--root", str(root)])


def test_format_js_ts_passes_and_installs_frozen(tmp_path, monkeypatch):
    root = js_repo(tmp_path, scripts={"format:check": "prettier --check ."})
    log = tmp_path / "pnpm.log"
    fake_pnpm(monkeypatch, tmp_path, log)
    assert format_js_ts.main(["--root", str(root)]) == EXIT_PASS
    args = log.read_text(encoding="utf-8")
    assert "install --frozen-lockfile --ignore-scripts" in args
    assert "run format:check" in args


def test_format_js_ts_fails_when_the_check_fails(tmp_path, monkeypatch):
    root = js_repo(tmp_path, scripts={"format:check": "prettier --check ."})
    fake_pnpm(monkeypatch, tmp_path, tmp_path / "pnpm.log", fail_when="run format:check")
    assert format_js_ts.main(["--root", str(root)]) == EXIT_FAIL


def test_build_js_ts_without_the_script_is_an_error(tmp_path, monkeypatch):
    root = js_repo(tmp_path)
    fake_pnpm(monkeypatch, tmp_path, tmp_path / "pnpm.log")
    with pytest.raises(GateError, match="build"):
        build_js_ts.main(["--root", str(root)])


def test_build_js_ts_passes(tmp_path, monkeypatch):
    root = js_repo(tmp_path, scripts={"build": "vite build"})
    log = tmp_path / "pnpm.log"
    fake_pnpm(monkeypatch, tmp_path, log)
    assert build_js_ts.main(["--root", str(root)]) == EXIT_PASS
    assert "run build" in log.read_text(encoding="utf-8")


def test_build_js_ts_fails_when_the_build_fails(tmp_path, monkeypatch):
    root = js_repo(tmp_path, scripts={"build": "vite build"})
    fake_pnpm(monkeypatch, tmp_path, tmp_path / "pnpm.log", fail_when="run build")
    assert build_js_ts.main(["--root", str(root)]) == EXIT_FAIL


def test_test_js_ts_without_vitest_is_an_error(tmp_path, monkeypatch):
    root = js_repo(tmp_path, scripts={"test": "vitest run"})
    fake_pnpm(monkeypatch, tmp_path, tmp_path / "pnpm.log")
    with pytest.raises(GateError, match="vitest"):
        test_js_ts.main(["--root", str(root)])


def test_test_js_ts_passes_and_runs_vitest(tmp_path, monkeypatch):
    root = js_repo(tmp_path, vitest=True)
    log = tmp_path / "pnpm.log"
    fake_pnpm(monkeypatch, tmp_path, log)
    assert test_js_ts.main(["--root", str(root)]) == EXIT_PASS
    assert "exec vitest run" in log.read_text(encoding="utf-8")


def test_test_js_ts_fails_when_a_test_fails(tmp_path, monkeypatch):
    root = js_repo(tmp_path, vitest=True)
    fake_pnpm(monkeypatch, tmp_path, tmp_path / "pnpm.log", fail_when="exec vitest run")
    assert test_js_ts.main(["--root", str(root)]) == EXIT_FAIL


def test_js_ts_install_failure_is_an_error(tmp_path, monkeypatch):
    # The locked install is a prerequisite: its failure is operational (exit 2).
    root = js_repo(tmp_path, scripts={"build": "vite build"})
    fake_pnpm(monkeypatch, tmp_path, tmp_path / "pnpm.log", fail_when="install")
    with pytest.raises(GateError, match="locked install"):
        build_js_ts.main(["--root", str(root)])


# --- the real dotnet invocations (the SDK and the NuGet gallery of this machine) ----------

requires_dotnet = pytest.mark.skipif(
    shutil.which("dotnet") is None or not host_reachable("api.nuget.org"),
    reason="dotnet or the NuGet gallery is not available (the gate runs the dotnet CLI)",
)

CONSOLE_UGLY = "namespace App;\npublic class Program{public static void Main(){int x=1;System.Console.WriteLine(x);}}\n"


def dotnet_scratch(tmp_path: Path, template: str = "console") -> Path:
    """A scratch dotnet project from the SDK templates (the templates ship with the SDK)."""
    root = tmp_path / "dotnet-repo"
    root.mkdir()
    # The xunit template must not be named `xunit` (the project name would collide with
    # the xunit package and NuGet reports a cycle, NU1108).
    name = "scratchtests" if template == "xunit" else "scratchapp"
    subprocess.run(["dotnet", "new", template, "-o", str(root / name)], check=True, capture_output=True)
    return root / name


@requires_dotnet
def test_build_dotnet_passes_on_a_scratch_project(tmp_path):
    project = dotnet_scratch(tmp_path)
    assert build_dotnet.main(["--root", str(project)]) == EXIT_PASS


@requires_dotnet
def test_build_dotnet_fails_on_a_broken_project(tmp_path):
    project = dotnet_scratch(tmp_path)
    (project / "Program.cs").write_text("this is not C#\n", encoding="utf-8")
    assert build_dotnet.main(["--root", str(project)]) == EXIT_FAIL


@requires_dotnet
def test_format_dotnet_passes_and_fails_on_unformatted_code(tmp_path):
    project = dotnet_scratch(tmp_path)
    assert format_dotnet.main(["--root", str(project)]) == EXIT_PASS
    (project / "Program.cs").write_text(CONSOLE_UGLY, encoding="utf-8")
    assert format_dotnet.main(["--root", str(project)]) == EXIT_FAIL


@requires_dotnet
def test_test_dotnet_passes_and_fails_on_a_failing_test(tmp_path):
    project = dotnet_scratch(tmp_path, template="xunit")
    assert test_dotnet.main(["--root", str(project)]) == EXIT_PASS
    test_file = project / "UnitTest1.cs"
    test_file.write_text(
        "namespace ScratchTests;\n\npublic class UnitTest1\n{\n    [Fact]\n    public void Test1()\n"
        "    {\n        Assert.False(true);\n    }\n}\n",
        encoding="utf-8",
    )
    assert test_dotnet.main(["--root", str(project)]) == EXIT_FAIL


# --- the real Maven invocations (the Maven Wrapper of this machine) ------------------------

# The JDK families the java-pack toolchain is verified on (decision D30: gjf 2.0.0 was
# verified on JDK 21 and JDK 25). The review fix C5: the real-Maven tests control the
# environment (MAVEN_SKIP_RC=1 and an explicit JAVA_HOME - the D30(b) lesson: a
# machine-local ~/.mavenrc must not decide the test) and skip honestly when the JDK family
# is outside the verified set.
VERIFIED_JDK_MAJORS = (21, 25)


def jdk_major() -> int | None:
    """The major version of the java on the PATH (the D30 family probe), or None."""
    java = shutil.which("java")
    if java is None:
        return None
    completed = subprocess.run([java, "-version"], capture_output=True, text=True)
    match = re.search(r'version "(\d+)', completed.stdout + completed.stderr)
    if not match:
        return None
    major = int(match.group(1))
    return major if major > 1 else 8  # the legacy 1.8 family


def maven_env(monkeypatch: pytest.MonkeyPatch) -> None:
    """The environment of a real-Maven test (decision D30(b), review fix C5):
    MAVEN_SKIP_RC=1 (a machine-local ~/.mavenrc must not decide the test) and an explicit
    JAVA_HOME from the java on the PATH (the family the marker verified)."""
    java = Path(shutil.which("java")).resolve()
    monkeypatch.setenv("JAVA_HOME", str(java.parents[1]))
    monkeypatch.setenv("MAVEN_SKIP_RC", "1")


requires_java_maven = pytest.mark.skipif(
    shutil.which("java") is None
    or shutil.which("mvn") is None
    or not host_reachable("repo.maven.apache.org")
    or jdk_major() not in VERIFIED_JDK_MAJORS,
    reason="java, the Maven CLI or Maven Central is not available, or the JDK family is outside the verified "
    "set 21/25 (decision D30); the gate runs the Maven Wrapper",
)

JAVA_UGLY = 'package demo;\npublic class Hello{public String greet(){return"hi";}}\n'


def maven_wrapper_repo(tmp_path: Path, *, spotless: str = "") -> Path:
    """A scratch Maven repo with the wrapper generated by `mvn wrapper:wrapper`."""
    root = tmp_path / "maven-repo"
    shutil.copytree(FIXTURES / "java-pom", root)
    if spotless:
        with_spotless(root, spotless)
    subprocess.run(["mvn", "-N", "-q", "wrapper:wrapper"], cwd=root, check=True, capture_output=True)
    return root


@requires_java_maven
def test_build_java_passes_on_a_scratch_project(tmp_path, monkeypatch):
    maven_env(monkeypatch)
    root = maven_wrapper_repo(tmp_path)
    assert build_java.main(["--root", str(root)]) == EXIT_PASS


@requires_java_maven
def test_build_java_fails_on_a_broken_source(tmp_path, monkeypatch):
    maven_env(monkeypatch)
    root = maven_wrapper_repo(tmp_path)
    source = root / "src" / "main" / "java" / "demo"
    source.mkdir(parents=True)
    (source / "Hello.java").write_text("this is not Java\n", encoding="utf-8")
    assert build_java.main(["--root", str(root)]) == EXIT_FAIL


@requires_java_maven
def test_test_java_passes_on_a_scratch_project(tmp_path, monkeypatch):
    maven_env(monkeypatch)
    root = maven_wrapper_repo(tmp_path)
    assert test_java.main(["--root", str(root)]) == EXIT_PASS


@requires_java_maven
def test_format_java_passes_after_apply_and_fails_on_unformatted_code(tmp_path, monkeypatch):
    # The real Spotless check (google-java-format): the unformatted code fails, the code
    # after `spotless:apply` passes.
    maven_env(monkeypatch)
    root = maven_wrapper_repo(tmp_path, spotless="full")
    source = root / "src" / "main" / "java" / "demo"
    source.mkdir(parents=True)
    (source / "Hello.java").write_text(JAVA_UGLY, encoding="utf-8")
    assert format_java.main(["--root", str(root)]) == EXIT_FAIL
    # The apply step carries its log on failure: a bare CalledProcessError hides the
    # formatter error (the CI JDK matrix failure surfaced as an opaque exit code 1).
    result = subprocess.run(
        ["./mvnw", "--batch-mode", "--no-transfer-progress", "spotless:apply"],
        cwd=root,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, f"spotless:apply failed:\n{result.stdout}\n{result.stderr}"
    assert format_java.main(["--root", str(root)]) == EXIT_PASS
