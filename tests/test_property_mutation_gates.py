# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""The property-test and mutation recipes (feat-6-gate-improvement-1-2-0, tasks
150.110 and 150.130; REQ-008): the detection per pack, the vacuous pass (this
repository carries python only), the wiring pre-checks (jqwik in the pom, fast-check and
the test:property script, @stryker-mutator/core and stryker.config.json) and the
invocation wiring with the fake tool stubs of phase 140 (pnpm is not installed here; the
js-ts wiring is covered by the fake-pnpm tests)."""

import json
import os
import shutil
from pathlib import Path

import pytest

from _lib import EXIT_ERROR, EXIT_FAIL, EXIT_PASS, GateError

import mutation_java
import mutation_js_ts
import property_test_java
import property_test_js_ts

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "pack-gates"
JAVA_RECIPES = [property_test_java, mutation_java]
JS_TS_RECIPES = [property_test_js_ts, mutation_js_ts]
ALL_RECIPES = [*JAVA_RECIPES, *JS_TS_RECIPES]


# --- the detection (the dead-code markers of the pack) ------------------------------------


@pytest.mark.parametrize("module", ALL_RECIPES)
def test_no_projects_passes(module, capsys: pytest.CaptureFixture[str]):
    # The dead-code "no language" pattern: this repository carries python only.
    assert module.main(["--root", str(FIXTURES / "no-markers")]) == EXIT_PASS
    assert "the recipe passes" in capsys.readouterr().out


@pytest.mark.parametrize("module", ALL_RECIPES)
def test_usage(module):
    assert module.main(["--bogus"]) == EXIT_ERROR


# --- the java wiring: a fake Maven Wrapper that logs its arguments -------------------------


def java_repo(tmp_path: Path, *, jqwik: bool = False) -> Path:
    """A scratch Maven repo (the java-pom fixture) with the tool wiring of the recipe."""
    root = tmp_path / "java-repo"
    shutil.copytree(FIXTURES / "java-pom", root)
    (root / "tools").mkdir()
    (root / "tools" / "versions.env").write_text("PIT_VERSION=1.30.2\n", encoding="utf-8")
    if jqwik:
        pom = (root / "pom.xml").read_text(encoding="utf-8")
        dep = (
            "    <dependency>\n"
            "      <groupId>net.jqwik</groupId>\n"
            "      <artifactId>jqwik</artifactId>\n"
            "      <version>1.10.2</version>\n"
            "      <scope>test</scope>\n"
            "    </dependency>\n"
        )
        (root / "pom.xml").write_text(
            pom.replace("</project>", "  <dependencies>\n" + dep + "  </dependencies>\n</project>\n"),
            encoding="utf-8",
        )
    return root


MVNW_LOG_STUB = """#!/usr/bin/env bash
printf '%s\\n' "$*" >> {log}
{echo}[[ -n "{fail_run}" ]] && exit {fail_run}
{extra}
exit 0
"""

# The PIT report of a green run: two mutations, one survived (the report is the
# deliverable of the mutation recipe; the score is a measure, not a gate).
MUTATIONS_XML = """<?xml version="1.0" encoding="UTF-8"?>
<mutations>
    <mutation status="KILLED">
        <mutatedClass>demo.Hello</mutatedClass>
        <mutatedMethod>greet</mutatedMethod>
        <lineNumber>3</lineNumber>
    </mutation>
    <mutation status="SURVIVED">
        <mutatedClass>demo.Hello</mutatedClass>
        <mutatedMethod>greet</mutatedMethod>
        <lineNumber>4</lineNumber>
    </mutation>
</mutations>
"""


def fake_mvnw(root: Path, log: Path, *, fail_run: str = "", extra: str = "", fail_output: str = "") -> None:
    """Write a fake ./mvnw that logs its arguments and runs the `extra` wiring.

    fail_run makes the run fail; fail_output carries the classification evidence of
    decision D31: a violation output makes the red run a finding (exit 1), an operational
    output (or none) makes it a GateError (exit 2). The evidence travels through a file
    (the script cats it), so quotes in the fixture output are never a shell problem.
    """
    script = root / "mvnw"
    echo = ""
    if fail_output:
        evidence = root / "mvnw-output.txt"
        evidence.write_text(fail_output, encoding="utf-8")
        echo = f"[[ -f {evidence} ]] && cat {evidence}\n"
    script.write_text(MVNW_LOG_STUB.format(log=log, fail_run=fail_run, extra=extra, echo=echo), encoding="utf-8")
    script.chmod(0o755)


@pytest.mark.parametrize("module", JAVA_RECIPES)
def test_java_gradle_only_is_an_error(module, tmp_path):
    root = tmp_path / "gradle-repo"
    shutil.copytree(FIXTURES / "java-gradle", root)
    with pytest.raises(GateError, match="Gradle marker"):
        module.main(["--root", str(root)])


@pytest.mark.parametrize("module", JAVA_RECIPES)
def test_java_without_wrapper_is_an_error(module, tmp_path):
    root = java_repo(tmp_path)
    with pytest.raises(GateError, match="Maven Wrapper"):
        module.main(["--root", str(root)])


def test_property_test_java_without_jqwik_is_an_error(tmp_path):
    # The roe-manifest precedent: a missing tooling pin is an operational error.
    root = java_repo(tmp_path)
    fake_mvnw(root, tmp_path / "mvnw.log")
    with pytest.raises(GateError, match="jqwik"):
        property_test_java.main(["--root", str(root)])


def test_property_test_java_passes_and_runs_the_pattern(tmp_path):
    root = java_repo(tmp_path, jqwik=True)
    log = tmp_path / "mvnw.log"
    fake_mvnw(root, log)
    assert property_test_java.main(["--root", str(root)]) == EXIT_PASS
    args = log.read_text(encoding="utf-8")
    assert "test" in args
    assert "-Dtest=*PropertyTest" in args


def test_property_test_java_fails_when_a_property_fails(tmp_path):
    # The violation class of the classification (decision D31): the property-test run
    # without a property test is a finding (exit 1).
    root = java_repo(tmp_path, jqwik=True)
    fake_mvnw(
        root,
        tmp_path / "mvnw.log",
        fail_run="1",
        fail_output='[ERROR] No tests matching pattern "*PropertyTest" were executed!',
    )
    assert property_test_java.main(["--root", str(root)]) == EXIT_FAIL


def test_property_test_java_operational_failure_is_an_error(tmp_path):
    # The operational class (decision D31): dependency resolution failed to run (exit 2).
    root = java_repo(tmp_path, jqwik=True)
    fake_mvnw(
        root,
        tmp_path / "mvnw.log",
        fail_run="1",
        fail_output="[ERROR] Could not resolve dependencies for project example:marker",
    )
    with pytest.raises(GateError, match="failed to run"):
        property_test_java.main(["--root", str(root)])


def test_mutation_java_passes_and_reports(tmp_path, capsys):
    root = java_repo(tmp_path)
    log = tmp_path / "mvnw.log"
    extra = (
        "mkdir -p target/pit-reports\n"
        "printf '%s' '" + MUTATIONS_XML + "' > target/pit-reports/mutations.xml\n"
        "printf '<html></html>' > target/pit-reports/index.html\n"
    )
    fake_mvnw(root, log, extra=extra)
    assert mutation_java.main(["--root", str(root)]) == EXIT_PASS
    args = log.read_text(encoding="utf-8")
    assert "test-compile" in args
    assert "org.pitest:pitest-maven:1.30.2:mutationCoverage" in args
    out = capsys.readouterr().out
    assert "2 mutation(s), 1 survived" in out


def test_mutation_java_passes_without_a_report(tmp_path, capsys):
    # A project without test source roots is skipped by PIT: green without a report.
    root = java_repo(tmp_path)
    fake_mvnw(root, tmp_path / "mvnw.log")
    assert mutation_java.main(["--root", str(root)]) == EXIT_PASS
    assert "made no report" in capsys.readouterr().out


def test_mutation_java_fails_when_the_run_fails(tmp_path):
    # The violation class of the classification (decision D31): the PIT red run (the
    # target tests fail without mutation) is a finding (exit 1).
    root = java_repo(tmp_path)
    fake_mvnw(
        root,
        tmp_path / "mvnw.log",
        fail_run="1",
        fail_output=(
            "[ERROR] 1 test did not pass without mutation when calculating line coverage. "
            "Mutation testing requires a green suite"
        ),
    )
    assert mutation_java.main(["--root", str(root)]) == EXIT_FAIL


def test_mutation_java_operational_failure_is_an_error(tmp_path):
    # The operational class (decision D31): PIT could not run any tests (the test-library
    # plugin is not wired): the run failed to run (exit 2), the tests are not red.
    root = java_repo(tmp_path)
    fake_mvnw(
        root,
        tmp_path / "mvnw.log",
        fail_run="1",
        fail_output=(
            "PIT >> SEVERE : Pitest could not run any tests. Please check that you have installed the pitest plugin"
        ),
    )
    with pytest.raises(GateError, match="failed to run"):
        mutation_java.main(["--root", str(root)])


# --- the js-ts wiring: a fake pnpm on the PATH that logs its arguments ---------------------


def js_repo(
    tmp_path: Path,
    *,
    fast_check: bool = False,
    property_script: bool = False,
    stryker: bool = False,
    config: bool = False,
) -> Path:
    """A scratch js-ts repo (the js-ts-package fixture) with the given wiring."""
    root = tmp_path / "js-repo"
    shutil.copytree(FIXTURES / "js-ts-package", root)
    package = json.loads((root / "package.json").read_text(encoding="utf-8"))
    deps: dict[str, str] = {}
    if fast_check:
        deps["fast-check"] = "3.23.3"
    if stryker:
        deps["@stryker-mutator/core"] = "10.1.1"
    if deps:
        package["devDependencies"] = deps
    scripts: dict[str, str] = {}
    if property_script:
        scripts["test:property"] = "vitest run src/test/property.test.ts"
    if scripts:
        package["scripts"] = scripts
    (root / "package.json").write_text(json.dumps(package, indent=2) + "\n", encoding="utf-8")
    (root / "pnpm-lock.yaml").write_text("lockfileVersion: '9.0'\nimporters:\n  .: {}\n", encoding="utf-8")
    if config:
        (root / "stryker.config.json").write_text(
            json.dumps(
                {
                    "$schema": "./node_modules/@stryker-mutator/core/schema/stryker-schema.json",
                    "mutate": ["src/**/*.ts"],
                },
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
    return root


PNPM_LOG_STUB = """#!/usr/bin/env bash
printf '%s\\n' "$*" >> {log}
if [[ -n "{fail_when}" && "$*" == *"{fail_when}"* ]]; then exit {fail_code}; fi
exit 0
"""


def fake_pnpm(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, log: Path, *, fail_when: str = "", fail_code: int = 1
) -> None:
    """Put a fake pnpm on the PATH: it logs its arguments and fails for `fail_when` (the phase-140 pattern)."""
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir(exist_ok=True)
    tool = bin_dir / "pnpm"
    tool.write_text(PNPM_LOG_STUB.format(log=log, fail_when=fail_when, fail_code=fail_code), encoding="utf-8")
    tool.chmod(0o755)
    monkeypatch.setenv("PATH", f"{bin_dir}{os.pathsep}{os.environ['PATH']}")


def test_property_test_js_ts_without_fast_check_is_an_error(tmp_path, monkeypatch):
    root = js_repo(tmp_path, property_script=True)
    fake_pnpm(tmp_path, monkeypatch, tmp_path / "pnpm.log")
    with pytest.raises(GateError, match="fast-check"):
        property_test_js_ts.main(["--root", str(root)])


def test_property_test_js_ts_without_the_script_is_an_error(tmp_path, monkeypatch):
    root = js_repo(tmp_path, fast_check=True)
    fake_pnpm(tmp_path, monkeypatch, tmp_path / "pnpm.log")
    with pytest.raises(GateError, match="test:property"):
        property_test_js_ts.main(["--root", str(root)])


def test_property_test_js_ts_passes_and_runs_the_script(tmp_path, monkeypatch):
    root = js_repo(tmp_path, fast_check=True, property_script=True)
    log = tmp_path / "pnpm.log"
    fake_pnpm(tmp_path, monkeypatch, log)
    assert property_test_js_ts.main(["--root", str(root)]) == EXIT_PASS
    args = log.read_text(encoding="utf-8")
    assert "install --frozen-lockfile --ignore-scripts" in args
    assert "run test:property" in args


def test_property_test_js_ts_fails_when_a_property_fails(tmp_path, monkeypatch):
    root = js_repo(tmp_path, fast_check=True, property_script=True)
    fake_pnpm(tmp_path, monkeypatch, tmp_path / "pnpm.log", fail_when="run test:property")
    assert property_test_js_ts.main(["--root", str(root)]) == EXIT_FAIL


def test_mutation_js_ts_without_stryker_is_an_error(tmp_path, monkeypatch):
    root = js_repo(tmp_path, config=True)
    fake_pnpm(tmp_path, monkeypatch, tmp_path / "pnpm.log")
    with pytest.raises(GateError, match="@stryker-mutator/core"):
        mutation_js_ts.main(["--root", str(root)])


def test_mutation_js_ts_without_the_config_is_an_error(tmp_path, monkeypatch):
    root = js_repo(tmp_path, stryker=True)
    fake_pnpm(tmp_path, monkeypatch, tmp_path / "pnpm.log")
    with pytest.raises(GateError, match="stryker.config.json"):
        mutation_js_ts.main(["--root", str(root)])


def test_mutation_js_ts_passes_and_runs_stryker(tmp_path, monkeypatch):
    root = js_repo(tmp_path, stryker=True, config=True)
    log = tmp_path / "pnpm.log"
    fake_pnpm(tmp_path, monkeypatch, log)
    assert mutation_js_ts.main(["--root", str(root)]) == EXIT_PASS
    args = log.read_text(encoding="utf-8")
    assert "install --frozen-lockfile --ignore-scripts" in args
    assert "exec stryker run" in args


def test_mutation_js_ts_fails_when_the_run_fails(tmp_path, monkeypatch):
    root = js_repo(tmp_path, stryker=True, config=True)
    fake_pnpm(tmp_path, monkeypatch, tmp_path / "pnpm.log", fail_when="exec stryker run")
    assert mutation_js_ts.main(["--root", str(root)]) == EXIT_FAIL
