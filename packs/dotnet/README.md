# .NET (C#) gate pack

Gates for a C# / .NET repository. Part of the CI gate standard
(biz.dfch.CiGateCi); the core gates stay, this pack adds the .NET ones.

## Tools and pins

| Tool | Pin | Source |
|---|---|---|
| .NET SDK | 10.0.116 (feature band 10.0.1xx) | `global.json`, `DOTNET_SDK_VERSION` |
| roe | 1.5.2 | `ROE_VERSION` (pinned dotnet tool manifest; the dead-code gate) |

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

## Adoption

1. Add `global.json` (sdk.version = DOTNET_SDK_VERSION, rollForward latestPatch).
2. Copy the recipes into the justfile; add a CI job per recipe; the setup action
   installs the SDK from `global.json`.
3. Set `.editorconfig` and `Directory.Build.props` (TreatWarningsAsErrors).

## Reference

GraphMgr feat-25-ci-foundation (format-dotnet, build, test-unit,
test-architecture).
