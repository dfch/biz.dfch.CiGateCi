---
classification: null
created: '2026-12-29T09:31:29.372+01:00'
id: df3be9c2-d83c-4b4e-aa97-66e502808145
status: draft
type: txt
updated: '2026-12-29T09:31:29.372+01:00'
version: 1.0.0
---

# Gate format-dotnet

Zweck: der C#-Code folgt .editorconfig (feat-6-gate-improvement-1-2-0, task 140.120;
REQ-007; das GraphMgr-dotnet-Trio als Modell, packs/dotnet/README.md). Das Gate erkennt die
dotnet-Projekte an der Wurzel des Repositorys (die dead-code-Erkennungsmarker): die
Lösungen (*.sln, *.slnx), sonst die Projekte (*.csproj). Ein Repository ohne Marker hat kein
dotnet-Projekt; das Gate besteht mit einer informationalen Zeile (das dead-code-"no
language"-Muster). Für jeden Anker führt es das Locked-Restore aus (`dotnet restore
--locked-mode <anchor>`; die Lock-Datei packages.lock.json ist committet - das GraphMgr-
Modell), dann `dotnet format <anchor> --no-restore --verify-no-changes`. Das Gate ändert
nie eine Datei: es scheitert (Exit-Code 1), wenn der Formatter etwas ändern würde.

Die Toolchain ist das .NET-SDK aus global.json (das dotnet-Paket dokumentiert sie; die
Setup-Action eines konsumierenden Repositorys installiert sie).

## Command

```text
just format-dotnet
```

Das Rezept startet das Gate-Skript `tools/gates/format_dotnet.py` mit `uv run --frozen
python`.

## Parameters

Über das Rezept keine. Das Skript akzeptiert `--root DIR` (die Tests verwenden
Fixture-Bäume und zur Laufzeit gebaute Scratch-Repositories).

## Exit codes

Der Haus-Vertrag 0/1/2.

- 0: der Code folgt .editorconfig (oder das Repository hat kein dotnet-Projekt - das Gate
  besteht leerlaufend mit einer informationalen Zeile).
- 1: ein Befund - der Formatter würde etwas ändern.
- 2: ein operationeller Fehler - dotnet fehlt, ein fehlgeschlagenes Locked-Restore.

## Findings and fix

`dotnet format` (ohne `--verify-no-changes`) ausführen, um den Formatter anzuwenden, die
Änderungen prüfen und committen. Ein Repository ohne dotnet-Projekt besteht leerlaufend -
das Gate ist für ein konsumierendes Repository, das eines trägt.

## CI job mapping

Der CI-Job `format-dotnet` führt `just format-dotnet` mit einem Timeout von 15 Minuten
aus; die Job-ID ist der Rezeptname. Der Job gehört zu ci.yml; er besteht leerlaufend in
einem Repository ohne dotnet-Projekt.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Aktualisierungen

<!-- Neuester Eintrag zuerst -- neue Einträge direkt unter diesem Kommentar einfügen. -->

### 2026-12-29 08:29:54.927+00:00 - Erstellt

Das Rezept-TXT des `format-dotnet`-Gates (feat-6, REQ-007): Zweck, Befehl, Parameter, Exit-Codes, Befund-Interpretation und Fix, CI-Job-Zuordnung.
