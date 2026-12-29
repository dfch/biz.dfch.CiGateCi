# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""The per-pack coverage gates (feat-6-gate-improvement-1-2-0, task 150.100; REQ-008):
the detection per pack, the vacuous pass (this repository is python-only: coverage-python
makes the report of the pytest suite, the other three pass vacuously), the report-first
threshold semantics (no threshold: pass; threshold met: pass; threshold unmet: fail) on
fixture trees with fake tool stubs, and the real python run behind the toolchain skip
marker (the phase-140 pattern: pnpm is not installed here, the js-ts wiring is covered
by the fake-pnpm tests)."""

import json
import os
import shutil
import socket
import subprocess
from pathlib import Path

import pytest

from _lib import EXIT_ERROR, EXIT_FAIL, EXIT_PASS, GateError, coverage_threshold

import coverage_dotnet
import coverage_java
import coverage_js_ts
import coverage_python

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "pack-gates"
ALL_GATES = [coverage_python, coverage_java, coverage_js_ts, coverage_dotnet]


def host_reachable(host: str, port: int = 443) -> bool:
    """True when host:port answers (the toolchain install needs the network)."""
    try:
        with socket.create_connection((host, port), timeout=3):
            return True
    except OSError:
        return False


# --- the detection (the dead-code markers of the pack) ------------------------------------


@pytest.mark.parametrize("module", ALL_GATES)
def test_no_projects_passes(module, capsys: pytest.CaptureFixture[str]):
    # The dead-code "no language" pattern: this repository carries python only.
    assert module.main(["--root", str(FIXTURES / "no-markers")]) == EXIT_PASS
    assert "the gate passes" in capsys.readouterr().out


@pytest.mark.parametrize("module", ALL_GATES)
def test_usage(module):
    assert module.main(["--bogus"]) == EXIT_ERROR


def python_repo(tmp_path: Path, versions: str = "COVERAGE_VERSION=7.18.1\n") -> Path:
    """A scratch python repo (the pyproject marker) with the versions file."""
    root = tmp_path / "python-repo"
    root.mkdir()
    (root / "pyproject.toml").write_text('[project]\nname = "scratch"\nversion = "0.1.0"\n', encoding="utf-8")
    (root / "tools").mkdir()
    (root / "tools" / "versions.env").write_text(versions, encoding="utf-8")
    return root


# --- the threshold config (the shared reader of _lib) -------------------------------------


def test_threshold_missing_file_is_none(tmp_path):
    assert coverage_threshold(tmp_path, "python") is None


def test_threshold_line_of_one_pack(tmp_path):
    (tmp_path / "tools").mkdir()
    (tmp_path / "tools" / "coverage").mkdir()
    (tmp_path / "tools" / "coverage" / "thresholds.txt").write_text("# comment\n\npython 85\n", encoding="utf-8")
    assert coverage_threshold(tmp_path, "python") == 85.0
    assert coverage_threshold(tmp_path, "java") is None


@pytest.mark.parametrize(
    "line",
    [
        "python eighty",  # not a number
        "ruby 85",  # no such pack
        "python 101",  # above 100
        "python",  # no percent
        "python 85 90",  # two percents
    ],
)
def test_threshold_bad_line_stops(tmp_path, line):
    (tmp_path / "tools").mkdir()
    (tmp_path / "tools" / "coverage").mkdir()
    (tmp_path / "tools" / "coverage" / "thresholds.txt").write_text(line + "\n", encoding="utf-8")
    with pytest.raises(GateError):
        coverage_threshold(tmp_path, "python")


def test_threshold_twice_stops(tmp_path):
    (tmp_path / "tools").mkdir()
    (tmp_path / "tools" / "coverage").mkdir()
    (tmp_path / "tools" / "coverage" / "thresholds.txt").write_text("python 80\npython 85\n", encoding="utf-8")
    with pytest.raises(GateError):
        coverage_threshold(tmp_path, "python")


def write_threshold(root: Path, pack: str, percent: str) -> None:
    (root / "tools" / "coverage").mkdir(parents=True, exist_ok=True)
    (root / "tools" / "coverage" / "thresholds.txt").write_text(f"{pack} {percent}\n", encoding="utf-8")


# --- coverage-python: a fake uv that logs its arguments -----------------------------------

UV_STUB = """#!/usr/bin/env bash
printf '%s\\n' "$*" >> {log}
case "$*" in
  *"import pytest"*) exit {pytest_code};;
  *"coverage run"*)
    [[ -n "{fail_run}" ]] && exit {fail_run}
    printf '' > .coverage
    exit 0;;
  *"coverage json"*)
    out=""
    args=("$@")
    for i in "${{!args[@]}}"; do
      if [[ "${{args[$i]}}" == "-o" ]]; then out="${{args[$((i + 1))]}}"; fi
    done
    printf '%s' '{coverage_json}' > "$out"
    exit 0;;
  *"coverage html"*)
    args=("$@")
    for i in "${{!args[@]}}"; do
      if [[ "${{args[$i]}}" == "-d" ]]; then mkdir -p "${{args[$((i + 1))]}}"; fi
    done
    exit 0;;
esac
exit 0
"""


def fake_uv(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    log: Path,
    *,
    pytest_code: int = 0,
    fail_run: str = "",
    coverage_json: str = '{"totals": {"percent_covered": 55.5}}',
) -> None:
    """Put a fake uv on the PATH: it logs its arguments and writes the fixture report."""
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir(exist_ok=True)
    tool = bin_dir / "uv"
    tool.write_text(
        UV_STUB.format(log=log, pytest_code=pytest_code, fail_run=fail_run, coverage_json=coverage_json),
        encoding="utf-8",
    )
    tool.chmod(0o755)
    monkeypatch.setenv("PATH", f"{bin_dir}{os.pathsep}{os.environ['PATH']}")


def test_coverage_python_passes_report_first(tmp_path, monkeypatch, capsys):
    root = python_repo(tmp_path)
    log = tmp_path / "uv.log"
    fake_uv(tmp_path, monkeypatch, log)
    assert coverage_python.main(["--root", str(root)]) == EXIT_PASS
    args = log.read_text(encoding="utf-8")
    assert "run --frozen --with coverage==7.18.1" in args
    assert "coverage run -m pytest" in args
    assert "coverage json" in args and "coverage html" in args
    assert (root / "build" / "coverage" / "coverage.json").is_file()
    assert (root / "build" / "coverage" / "html").is_dir()
    out = capsys.readouterr().out
    assert "55.50%" in out
    assert "report-first" in out


def test_coverage_python_threshold_met(tmp_path, monkeypatch):
    root = python_repo(tmp_path)
    fake_uv(tmp_path, monkeypatch, tmp_path / "uv.log")
    write_threshold(root, "python", "50")
    assert coverage_python.main(["--root", str(root)]) == EXIT_PASS


def test_coverage_python_threshold_unmet_fails(tmp_path, monkeypatch, capsys):
    root = python_repo(tmp_path)
    fake_uv(tmp_path, monkeypatch, tmp_path / "uv.log")
    write_threshold(root, "python", "90")
    assert coverage_python.main(["--root", str(root)]) == EXIT_FAIL
    assert "below the threshold" in capsys.readouterr().out


def test_coverage_python_red_suite_fails(tmp_path, monkeypatch):
    root = python_repo(tmp_path)
    fake_uv(tmp_path, monkeypatch, tmp_path / "uv.log", fail_run="1")
    assert coverage_python.main(["--root", str(root)]) == EXIT_FAIL


def test_coverage_python_without_pytest_is_an_error(tmp_path, monkeypatch):
    root = python_repo(tmp_path)
    fake_uv(tmp_path, monkeypatch, tmp_path / "uv.log", pytest_code=1)
    with pytest.raises(GateError, match="pytest is not installed"):
        coverage_python.main(["--root", str(root)])


def test_coverage_python_without_marker_passes(tmp_path, capsys):
    # No pyproject.toml and no uv.lock: the dead-code "no language" pattern.
    root = tmp_path / "empty"
    root.mkdir()
    assert coverage_python.main(["--root", str(root)]) == EXIT_PASS
    assert "no python project" in capsys.readouterr().out


# --- coverage-java: a fake Maven Wrapper that logs its arguments --------------------------

JACOCO_XML_55 = """<?xml version="1.0" encoding="UTF-8"?>
<report name="scratch">
    <counter type="INSTRUCTION" missed="10" covered="20"/>
    <counter type="LINE" missed="45" covered="55"/>
    <counter type="BRANCH" missed="10" covered="20"/>
</report>
"""

MVNW_STUB = """#!/usr/bin/env bash
printf '%s\\n' "$*" >> {log}
if [[ -n "{fail_run}" ]]; then
  printf '%s\\n' '[ERROR] Tests run: 1, Failures: 1, Errors: 0, Skipped: 0' '[ERROR] There are test failures.'
  exit {fail_run}
fi
mkdir -p target/site/jacoco
printf '<html></html>' > target/site/jacoco/index.html
printf '%s' '{jacoco_xml}' > target/site/jacoco/jacoco.xml
exit 0
"""


def java_repo(tmp_path: Path) -> Path:
    """A scratch Maven repo (the java-pom fixture) with the versions file."""
    root = tmp_path / "java-repo"
    shutil.copytree(FIXTURES / "java-pom", root)
    (root / "tools").mkdir()
    (root / "tools" / "versions.env").write_text("JACOCO_VERSION=0.8.16\n", encoding="utf-8")
    return root


def fake_mvnw(
    root: Path, log: Path, *, fail_run: str = "", jacoco_xml: str = JACOCO_XML_55, report: bool = True
) -> None:
    """Write a fake ./mvnw that logs its arguments and makes the fixture report."""
    script = root / "mvnw"
    stub = MVNW_STUB if report else "#!/usr/bin/env bash\nprintf '%s\\n' \"$*\" >> {log}\nexit {fail_run}\n"
    script.write_text(stub.format(log=log, fail_run=fail_run, jacoco_xml=jacoco_xml), encoding="utf-8")
    script.chmod(0o755)


@pytest.mark.parametrize("module", [coverage_java])
def test_java_gradle_only_is_an_error(module, tmp_path):
    root = tmp_path / "gradle-repo"
    shutil.copytree(FIXTURES / "java-gradle", root)
    with pytest.raises(GateError, match="Gradle marker"):
        module.main(["--root", str(root)])


def test_coverage_java_without_wrapper_is_an_error(tmp_path):
    root = java_repo(tmp_path)
    with pytest.raises(GateError, match="Maven Wrapper"):
        coverage_java.main(["--root", str(root)])


def test_coverage_java_passes_report_first(tmp_path, capsys):
    root = java_repo(tmp_path)
    log = tmp_path / "mvnw.log"
    fake_mvnw(root, log)
    assert coverage_java.main(["--root", str(root)]) == EXIT_PASS
    args = log.read_text(encoding="utf-8")
    assert "org.jacoco:jacoco-maven-plugin:0.8.16:prepare-agent" in args
    assert "test" in args and "org.jacoco:jacoco-maven-plugin:0.8.16:report" in args
    out = capsys.readouterr().out
    assert "LINE: 55/100 (55.00%)" in out
    assert "BRANCH: 20/30 (66.67%)" in out
    assert "report-first" in out


def test_coverage_java_threshold_met(tmp_path):
    root = java_repo(tmp_path)
    fake_mvnw(root, tmp_path / "mvnw.log")
    write_threshold(root, "java", "50")
    assert coverage_java.main(["--root", str(root)]) == EXIT_PASS


def test_coverage_java_threshold_unmet_fails(tmp_path, capsys):
    root = java_repo(tmp_path)
    fake_mvnw(root, tmp_path / "mvnw.log")
    write_threshold(root, "java", "90")
    assert coverage_java.main(["--root", str(root)]) == EXIT_FAIL
    assert "below the threshold" in capsys.readouterr().out


def test_coverage_java_red_run_fails(tmp_path):
    # The violation class of the classification (decision D31): the stub prints the
    # surefire failure output, so the red run is a finding (exit 1).
    root = java_repo(tmp_path)
    fake_mvnw(root, tmp_path / "mvnw.log", fail_run="1")
    assert coverage_java.main(["--root", str(root)]) == EXIT_FAIL


def test_coverage_java_operational_failure_is_an_error(tmp_path):
    # The operational class (decision D31): dependency resolution failed to run (exit 2).
    root = java_repo(tmp_path)
    log = tmp_path / "mvnw.log"
    script = root / "mvnw"
    script.write_text(
        f"#!/usr/bin/env bash\nprintf '%s\\n' \"$*\" >> {log}\n"
        "printf '%s\\n' '[ERROR] Could not resolve dependencies for project example:marker'\nexit 1\n",
        encoding="utf-8",
    )
    script.chmod(0o755)
    with pytest.raises(GateError, match="failed to run"):
        coverage_java.main(["--root", str(root)])


JACOCO_XML_NO_LINE = """<?xml version="1.0" encoding="UTF-8"?>
<report name="scratch">
    <counter type="INSTRUCTION" missed="10" covered="20"/>
</report>
"""


def test_coverage_java_threshold_without_a_line_counter_fails(tmp_path, capsys):
    # C6: the threshold is set but the report has no LINE counter (nothing to measure).
    root = java_repo(tmp_path)
    fake_mvnw(root, tmp_path / "mvnw.log", jacoco_xml=JACOCO_XML_NO_LINE)
    write_threshold(root, "java", "50")
    assert coverage_java.main(["--root", str(root)]) == EXIT_FAIL
    assert "no line to measure" in capsys.readouterr().out


def test_coverage_java_without_report_is_an_error(tmp_path):
    root = java_repo(tmp_path)
    fake_mvnw(root, tmp_path / "mvnw.log", report=False)
    with pytest.raises(GateError, match="report is not made"):
        coverage_java.main(["--root", str(root)])


# --- coverage-js-ts: a fake pnpm on the PATH that logs its arguments ----------------------

SUMMARY_55 = json.dumps({"total": {"lines": {"total": 100, "covered": 55, "skipped": 0, "pct": 55.0}}})

PNPM_STUB = """#!/usr/bin/env bash
printf '%s\\n' "$*" >> {log}
case "$*" in
  *install*) [[ -n "{fail_install}" ]] && exit 1; exit 0;;
  *"exec vitest run"*)
    [[ -n "{fail_run}" ]] && exit {fail_run}
    mkdir -p coverage
    printf '<html></html>' > coverage/index.html
    printf '%s' '{summary}' > coverage/coverage-summary.json
    exit 0;;
esac
exit 0
"""


def js_repo(tmp_path: Path, *, vitest: bool = True, provider: bool = True) -> Path:
    """A scratch js-ts repo (the js-ts-package fixture) with the given wiring."""
    root = tmp_path / "js-repo"
    shutil.copytree(FIXTURES / "js-ts-package", root)
    package = json.loads((root / "package.json").read_text(encoding="utf-8"))
    deps: dict[str, str] = {}
    if vitest:
        deps["vitest"] = "5.1.0"
    if provider:
        deps["@vitest/coverage-v8"] = "5.1.0"
    if deps:
        package["devDependencies"] = deps
    (root / "package.json").write_text(json.dumps(package, indent=2) + "\n", encoding="utf-8")
    (root / "pnpm-lock.yaml").write_text("lockfileVersion: '9.0'\nimporters:\n  .: {}\n", encoding="utf-8")
    return root


def fake_pnpm(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    log: Path,
    *,
    fail_run: str = "",
    fail_install: str = "",
    summary: str = SUMMARY_55,
) -> None:
    """Put a fake pnpm on the PATH: it logs its arguments and writes the fixture report."""
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir(exist_ok=True)
    tool = bin_dir / "pnpm"
    tool.write_text(
        PNPM_STUB.format(log=log, fail_run=fail_run, fail_install=fail_install, summary=summary), encoding="utf-8"
    )
    tool.chmod(0o755)
    monkeypatch.setenv("PATH", f"{bin_dir}{os.pathsep}{os.environ['PATH']}")


def test_coverage_js_ts_without_vitest_is_an_error(tmp_path, monkeypatch):
    root = js_repo(tmp_path, vitest=False)
    fake_pnpm(tmp_path, monkeypatch, tmp_path / "pnpm.log")
    with pytest.raises(GateError, match="vitest"):
        coverage_js_ts.main(["--root", str(root)])


def test_coverage_js_ts_without_provider_is_an_error(tmp_path, monkeypatch):
    root = js_repo(tmp_path, provider=False)
    fake_pnpm(tmp_path, monkeypatch, tmp_path / "pnpm.log")
    with pytest.raises(GateError, match="coverage-v8"):
        coverage_js_ts.main(["--root", str(root)])


def test_coverage_js_ts_passes_report_first(tmp_path, monkeypatch, capsys):
    root = js_repo(tmp_path)
    log = tmp_path / "pnpm.log"
    fake_pnpm(tmp_path, monkeypatch, log)
    assert coverage_js_ts.main(["--root", str(root)]) == EXIT_PASS
    args = log.read_text(encoding="utf-8")
    assert "install --frozen-lockfile --ignore-scripts" in args
    assert "exec vitest run --coverage" in args
    assert "--coverage.reporter=json-summary" in args
    assert (root / "coverage" / "coverage-summary.json").is_file()
    assert "55.00%" in capsys.readouterr().out


def test_coverage_js_ts_threshold_unmet_fails(tmp_path, monkeypatch):
    root = js_repo(tmp_path)
    fake_pnpm(tmp_path, monkeypatch, tmp_path / "pnpm.log")
    write_threshold(root, "js-ts", "90")
    assert coverage_js_ts.main(["--root", str(root)]) == EXIT_FAIL


def test_coverage_js_ts_red_run_fails(tmp_path, monkeypatch):
    root = js_repo(tmp_path)
    fake_pnpm(tmp_path, monkeypatch, tmp_path / "pnpm.log", fail_run="1")
    assert coverage_js_ts.main(["--root", str(root)]) == EXIT_FAIL


def test_coverage_js_ts_install_failure_is_an_error(tmp_path, monkeypatch):
    root = js_repo(tmp_path)
    fake_pnpm(tmp_path, monkeypatch, tmp_path / "pnpm.log", fail_install="1")
    with pytest.raises(GateError, match="locked install"):
        coverage_js_ts.main(["--root", str(root)])


def test_coverage_js_ts_cleanup_is_narrow(tmp_path, monkeypatch, capsys):
    # Decision D31 (review fix D1): the cleanup deletes only the two report artifacts the
    # gate reads - a consuming repository keeps its own coverage artifacts in coverage/,
    # and no old report can pass for the new one (the stale summary is deleted, so the
    # gate reads the new 55% and stops below the 60% threshold).
    root = js_repo(tmp_path)
    log = tmp_path / "pnpm.log"
    fake_pnpm(tmp_path, monkeypatch, log)
    coverage = root / "coverage"
    coverage.mkdir()
    (coverage / "badge.svg").write_text("<svg>the artifact of the consumer</svg>\n", encoding="utf-8")
    (coverage / "coverage-summary.json").write_text(json.dumps({"total": {"lines": {"pct": 99.0}}}), encoding="utf-8")
    write_threshold(root, "js-ts", "60")
    assert coverage_js_ts.main(["--root", str(root)]) == EXIT_FAIL
    assert "below the threshold" in capsys.readouterr().out
    assert (coverage / "badge.svg").is_file()  # the consumer artifact survives


# --- coverage-dotnet: a fake dotnet on the PATH that logs its arguments -------------------

COBERTURA_55 = """<?xml version="1.0" encoding="utf-8"?>
<coverage line-rate="0.55" lines-covered="55" lines-valid="100">
  <packages />
</coverage>
"""

DOTNET_STUB = """#!/usr/bin/env bash
printf '%s\\n' "$*" >> {log}
case "$*" in
  *test*)
    [[ -n "{fail_test}" ]] && exit {fail_test}
    guid="$(cat /proc/sys/kernel/random/uuid 2>/dev/null || echo 11111111-2222-3333-4444-555555555555)"
    mkdir -p "TestResults/$guid"
    printf '%s' '{cobertura}' > "TestResults/$guid/coverage.cobertura.xml"
    exit 0;;
  *restore*) [[ -n "{fail_restore}" ]] && exit {fail_restore}; exit 0;;
esac
exit 0
"""


def dotnet_repo(tmp_path: Path) -> Path:
    """A scratch dotnet repo (the dotnet-csproj fixture)."""
    root = tmp_path / "dotnet-repo"
    shutil.copytree(FIXTURES / "dotnet-csproj", root)
    return root


def fake_dotnet(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    log: Path,
    *,
    fail_restore: str = "",
    fail_test: str = "",
    report: bool = True,
    cobertura: str = COBERTURA_55,
) -> None:
    """Put a fake dotnet on the PATH: it logs its arguments and writes the fixture report."""
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir(exist_ok=True)
    tool = bin_dir / "dotnet"
    stub = DOTNET_STUB if report else "#!/usr/bin/env bash\nprintf '%s\\n' \"$*\" >> {log}\nexit 0\n"
    tool.write_text(
        stub.format(log=log, fail_restore=fail_restore, fail_test=fail_test, cobertura=cobertura), encoding="utf-8"
    )
    tool.chmod(0o755)
    monkeypatch.setenv("PATH", f"{bin_dir}{os.pathsep}{os.environ['PATH']}")


def test_coverage_dotnet_passes_report_first(tmp_path, monkeypatch, capsys):
    root = dotnet_repo(tmp_path)
    log = tmp_path / "dotnet.log"
    fake_dotnet(tmp_path, monkeypatch, log)
    assert coverage_dotnet.main(["--root", str(root)]) == EXIT_PASS
    args = log.read_text(encoding="utf-8")
    assert "restore --locked-mode App.csproj" in args
    assert "test App.csproj -c Release --no-restore --collect:XPlat Code Coverage" in args
    out = capsys.readouterr().out
    assert "lines 55/100" in out
    assert "report-first" in out


def test_coverage_dotnet_threshold_unmet_fails(tmp_path, monkeypatch):
    root = dotnet_repo(tmp_path)
    fake_dotnet(tmp_path, monkeypatch, tmp_path / "dotnet.log")
    write_threshold(root, "dotnet", "90")
    assert coverage_dotnet.main(["--root", str(root)]) == EXIT_FAIL


def test_coverage_dotnet_threshold_met(tmp_path, monkeypatch):
    root = dotnet_repo(tmp_path)
    fake_dotnet(tmp_path, monkeypatch, tmp_path / "dotnet.log")
    write_threshold(root, "dotnet", "50")
    assert coverage_dotnet.main(["--root", str(root)]) == EXIT_PASS


def test_coverage_dotnet_red_test_fails(tmp_path, monkeypatch):
    root = dotnet_repo(tmp_path)
    fake_dotnet(tmp_path, monkeypatch, tmp_path / "dotnet.log", fail_test="1")
    assert coverage_dotnet.main(["--root", str(root)]) == EXIT_FAIL


def test_coverage_dotnet_restore_failure_is_an_error(tmp_path, monkeypatch):
    root = dotnet_repo(tmp_path)
    fake_dotnet(tmp_path, monkeypatch, tmp_path / "dotnet.log", fail_restore="1")
    with pytest.raises(GateError, match="locked restore"):
        coverage_dotnet.main(["--root", str(root)])


def test_coverage_dotnet_without_report_is_an_error(tmp_path, monkeypatch):
    root = dotnet_repo(tmp_path)
    fake_dotnet(tmp_path, monkeypatch, tmp_path / "dotnet.log", report=False)
    with pytest.raises(GateError, match="coverlet.collector"):
        coverage_dotnet.main(["--root", str(root)])


def test_coverage_dotnet_stray_report_does_not_enter_the_aggregate(tmp_path, monkeypatch):
    # Decision D31 (review fix D2): the aggregate is scoped to this run's output folder
    # (TestResults/) - a stray report elsewhere in the tree cannot enter it. The stray
    # carries 100% and the run report 55%: the 60% threshold stops the gate only because
    # the stray is NOT aggregated (with the stray the aggregate would be 77.5% and pass).
    root = dotnet_repo(tmp_path)
    fake_dotnet(tmp_path, monkeypatch, tmp_path / "dotnet.log")
    stray = root / "stray"
    stray.mkdir()
    (stray / "coverage.cobertura.xml").write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n<coverage lines-covered="100" lines-valid="100">\n'
        "  <packages />\n</coverage>\n",
        encoding="utf-8",
    )
    write_threshold(root, "dotnet", "60")
    assert coverage_dotnet.main(["--root", str(root)]) == EXIT_FAIL


def test_coverage_dotnet_threshold_without_line_counters_fails(tmp_path, monkeypatch, capsys):
    # C6: the threshold is set but the reports have no line to measure.
    root = dotnet_repo(tmp_path)
    fake_dotnet(
        tmp_path,
        monkeypatch,
        tmp_path / "dotnet.log",
        cobertura=(
            '<?xml version="1.0" encoding="utf-8"?>\n<coverage lines-covered="0" lines-valid="0">\n'
            "  <packages />\n</coverage>\n"
        ),
    )
    write_threshold(root, "dotnet", "50")
    assert coverage_dotnet.main(["--root", str(root)]) == EXIT_FAIL
    assert "no line to measure" in capsys.readouterr().out


# --- the real python run (the pytest suite of this machine; the report is the deliverable) -

requires_pypi = pytest.mark.skipif(
    not host_reachable("pypi.org"),
    reason="the PyPI is not reachable (the scratch project needs `uv lock`)",
)

SCRATCH_PYPROJECT = """[project]
name = "coverage-scratch"
version = "0.1.0"
requires-python = ">=3.14,<3.15"
dependencies = []

[dependency-groups]
dev = ["pytest>=9.2.0,<10"]
"""


@requires_pypi
def test_coverage_python_end_to_end(tmp_path):
    """The real run: a scratch project under coverage.py; report-first, then the threshold."""
    root = tmp_path / "scratch"
    (root / "tools").mkdir(parents=True)
    (root / "tools" / "versions.env").write_text("COVERAGE_VERSION=7.18.1\n", encoding="utf-8")
    (root / "pyproject.toml").write_text(SCRATCH_PYPROJECT, encoding="utf-8")
    (root / "mod.py").write_text(
        "def add(a, b):\n    return a + b\n\n\ndef unused(a):\n    return a * 2\n", encoding="utf-8"
    )
    (root / "test_mod.py").write_text(
        "from mod import add\n\ndef test_add():\n    assert add(1, 2) == 3\n", encoding="utf-8"
    )
    locked = subprocess.run(["uv", "lock"], cwd=root, capture_output=True)
    assert locked.returncode == 0, locked.stderr.decode()

    # Report-first: no threshold, the suite green -> pass, the report is made.
    assert coverage_python.main(["--root", str(root)]) == EXIT_PASS
    report = root / "build" / "coverage" / "coverage.json"
    assert report.is_file()
    measured = json.loads(report.read_text(encoding="utf-8"))["totals"]["percent_covered"]
    assert (root / "build" / "coverage" / "html" / "index.html").is_file()

    # The threshold from the measured baseline: above it the gate stops, at or below it passes.
    write_threshold(root, "python", f"{measured + 1}")
    assert coverage_python.main(["--root", str(root)]) == EXIT_FAIL
    write_threshold(root, "python", f"{measured}")
    assert coverage_python.main(["--root", str(root)]) == EXIT_PASS
