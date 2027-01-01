---
classification: null
created: '2026-12-29T09:30:21.783+01:00'
id: 154c2ae0-52a7-41c4-b55f-169f148564bb
status: draft
type: txt
updated: '2026-12-29T09:30:21.783+01:00'
version: 1.0.0
---

# Gate build-dotnet

Purpose: the dotnet projects build in Release with 0 warnings (feat-6-gate-improvement-1-2-0,
task 140.120; REQ-007; the GraphMgr dotnet trio as the model, packs/dotnet/README.md). The
gate detects the dotnet projects at the root of the repository (the dead-code detection
markers): the solutions (*.sln, *.slnx), else the projects (*.csproj). A repository without
a marker has no dotnet project; the gate passes with an informational line (the dead-code
"no language" pattern). For every anchor it runs the locked restore (`dotnet restore
--locked-mode <anchor>`; the lock file packages.lock.json is committed - the GraphMgr
model), then `dotnet build <anchor> -c Release --no-restore /warnaserror`: Release
configuration, warnings as errors (Directory.Build.props may set TreatWarningsAsErrors, the
switch makes the gate self-contained).

The toolchain is the .NET SDK of global.json (the dotnet pack documents it; the setup
action of a consuming repository installs it).

## Command

```text
just build-dotnet
```

The recipe starts the gate script `tools/gates/build_dotnet.py` with `uv run --frozen
python`.

## Parameters

None through the recipe. The script accepts `--root DIR` (the tests use fixture trees and
runtime-built scratch repos).

## Exit codes

The house contract 0/1/2.

- 0: the projects build in Release with 0 warnings (or the repository has no dotnet
  project - the gate passes vacuously with an informational line).
- 1: a finding - the build fails or a warning became an error.
- 2: an operational error - dotnet missing, a failed locked restore.

## Findings and fix

Fix the build error or the warning the build reports; the warnings-as-errors switch makes
every compiler warning a stop. A repository without a dotnet project passes vacuously -
the gate is for a consuming repository that carries one.

## CI job mapping

The CI job `build-dotnet` runs `just build-dotnet` with a 15-minute timeout; the job id is
the recipe name. The job belongs to ci.yml; it passes vacuously in a repository without a
dotnet project.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Updates

<!-- Newest entry first -- prepend new entries directly below this comment. -->

### 2026-12-29 08:29:54.927+00:00 - Created

The recipe TXT of the `build-dotnet` gate (feat-6, REQ-007): purpose, command, parameters, exit codes, finding interpretation and fix, CI job mapping.
