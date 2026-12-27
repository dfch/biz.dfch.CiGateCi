# .NET (C#) gate pack

Gates for a C# / .NET repository. Part of the CI gate standard
(biz.dfch.CiGateCi); the core gates stay, this pack adds the .NET ones.

## Tools and pins

| Tool | Pin | Source |
|---|---|---|
| .NET SDK | 10.0.116 (feature band 10.0.1xx) | `global.json`, `DOTNET_SDK_VERSION` |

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

## Adoption

1. Add `global.json` (sdk.version = DOTNET_SDK_VERSION, rollForward latestPatch).
2. Copy the recipes into the justfile; add a CI job per recipe; the setup action
   installs the SDK from `global.json`.
3. Set `.editorconfig` and `Directory.Build.props` (TreatWarningsAsErrors).

## Reference

GraphMgr feat-25-ci-foundation (format-dotnet, build, test-unit,
test-architecture).
