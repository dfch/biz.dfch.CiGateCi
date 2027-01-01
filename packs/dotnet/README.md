# .NET (C#) gate pack

Gates for a C# / .NET repository. Part of the CI gate standard
(biz.dfch.CiGateCi); the core gates stay, this pack adds the .NET ones.

## Tools and pins

| Tool | Pin | Source |
|---|---|---|
| .NET SDK | 10.0.116 (feature band 10.0.1xx) | `global.json` (the consumer-side pin; the standard's tools/versions.env carries no SDK key - the setup action of the consuming repository installs the SDK from `global.json`) |
| roe | 1.5.2 | `ROE_VERSION` (a standard pin of tools/versions.env; pinned dotnet tool manifest; the dead-code gate) |

`global.json` rolls forward to the latest patch of the band only. The setup
action installs the SDK from `global.json` (`actions/setup-dotnet` with
`global-json-file`).

## Gates

```just
# Gate: the C# code follows .editorconfig.
format-dotnet:
    @dotnet format --verify-no-changes

# Gate: the solution builds with 0 warnings.
build:
    @dotnet build -c Release /warnaserror

# Gate: the unit tests pass.
test-unit:
    @dotnet test -c Release --no-build
```

## Dead code: the dead-code gate (feat-6, phase 130)

The standard `dead-code` recipe (tools/gates/dead_code.py) is the dead-code gate of
the dotnet pack: it detects a `*.csproj`, `*.sln` or `*.slnx` file at the root and
runs roe dead-code (pinned as `ROE_VERSION` of tools/versions.env - the pinning rule:
a pinned dotnet tool manifest). The gate is blocking by default: exit 1 on any
finding, no WARN mode.

Adoption: the consuming repository pins roe in its dotnet tool manifest and commits
it (`.config/dotnet-tools.json` or `dotnet-tools.json` at the root):

```bash
dotnet new tool-manifest
dotnet tool install --local roe --version 1.5.2
```

The gate verifies that the manifest pins `ROE_VERSION` (a wrong or a missing pin is
an operational error, exit 2), runs `dotnet tool restore` and `dotnet roe dead-code`
over the repository.

A finding is removed only through explicit configuration: the `roe.json` config at
the root (roe discovers it automatically) - the `entryPoints` file globs (every
declaration in a matching file counts as used), the `roots` symbols (entry points roe
cannot see, e.g. string-based reflection) and the `deadCode.ignore` globs (drop a
finding).

```just
# Gate: the dead code of the repository, per language pack (dotnet: roe).
dead-code:
    @uv run --frozen python tools/gates/dead_code.py
```

One CI job (job id `dead-code`).

## Build, format and test: the per-pack gates (feat-6, phase 140)

The standard carries the dotnet trio of the GraphMgr model (REQ-007, decision D25):

```just
# Gate: the C# code follows .editorconfig.
format-dotnet:
    @uv run --frozen python tools/gates/format_dotnet.py

# Gate: the dotnet projects build in Release with 0 warnings.
build-dotnet:
    @uv run --frozen python tools/gates/build_dotnet.py

# Gate: the unit tests of the dotnet projects pass.
test-dotnet:
    @uv run --frozen python tools/gates/test_dotnet.py
```

One CI job per recipe (the job ids `format-dotnet`, `build-dotnet`, `test-dotnet`).

Detection: the gates find the dotnet projects at the root of the repository - the
solutions (`*.sln`, `*.slnx`), else the projects (`*.csproj`), the dead-code detection
markers. A repository without a marker passes the gate with an informational line (the
dead-code "no language" pattern).

The invocations (the toolchain is the .NET SDK of `global.json`; the setup action of a
consuming repository installs it):

* `format-dotnet`: `dotnet restore --locked-mode <anchor>` then `dotnet format
  <anchor> --no-restore --verify-no-changes` - the gate never changes a file; a finding
  means the formatter would change something (run `dotnet format <anchor>` and commit).
* `build-dotnet`: the locked restore then `dotnet build <anchor> -c Release
  --no-restore /warnaserror` - Release configuration, warnings as errors (the
  `Directory.Build.props` of the Adoption section sets the same for an IDE build).
* `test-dotnet`: the locked restore then `dotnet test <anchor> -c Release --no-restore`.

The locked restore is the lock-file discipline of the pack: `packages.lock.json` is
committed (the GraphMgr model); a failed locked restore is an operational error (exit
2). The exit codes are the house contract: 0 pass, 1 a finding, 2 an operational error
(the SDK missing, a failed restore).

## Optional Tier 2: coverage (feat-6, phase 150)

The standard carries the dotnet coverage recipe (REQ-008; decision D26). It is OPT-IN
("adopted per consuming repository"); this repository carries no dotnet project, the
recipe passes here vacuously (the dead-code "no language" pattern).

```just
# Gate: the coverage report of the dotnet pack with coverlet, report-first.
coverage-dotnet:
    @uv run --frozen python tools/gates/coverage_dotnet.py
```

`coverage-dotnet` is a per-PR gate (one CI job, job id `coverage-dotnet`): the locked
restore, then `dotnet test <anchor> -c Release --no-restore --collect:XPlat Code
Coverage` (the coverlet VSTest collector - the SDK test templates wire
`coverlet.collector` by default; the test project must carry it, a run without a
coverage report is an operational error with guidance). The report is the deliverable
(`TestResults/`: coverage.cobertura.xml, keep it out of git). REPORT-FIRST: no
threshold at adoption; a consuming repository sets the threshold from its measured
baseline: one line `dotnet <percent>` in `tools/coverage/thresholds.txt` (the gate
compares the aggregate over the coverage reports of the run - TestResults/, cleared
before the run; decision D31).

The exit codes are the house contract: 0 pass, 1 a finding (the suite is red or the
coverage is below the threshold), 2 an operational error (the SDK missing, a failed
locked restore, no coverage report made).

## Adoption

1. Add `global.json` (sdk.version = the SDK version of the repository, rollForward
   latestPatch - the consumer-side pin; the standard's tools/versions.env carries no SDK
   key).
2. Copy the recipes into the justfile; add a CI job per recipe; the setup action
   installs the SDK from `global.json`.
3. Set `.editorconfig` and `Directory.Build.props` (TreatWarningsAsErrors).

## Reference

GraphMgr feat-25-ci-foundation (format-dotnet, build, test-unit,
test-architecture).
