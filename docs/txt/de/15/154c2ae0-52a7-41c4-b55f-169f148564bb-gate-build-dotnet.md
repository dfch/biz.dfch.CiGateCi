---
classification: null
created: '2026-12-29T09:31:29.427+01:00'
id: 154c2ae0-52a7-41c4-b55f-169f148564bb
status: draft
type: txt
updated: '2026-12-29T09:31:29.427+01:00'
version: 1.0.0
---

# Gate build-dotnet

Zweck: die dotnet-Projekte bauen in Release mit 0 Warnungen (feat-6-gate-improvement-1-2-0,
task 140.120; REQ-007; das GraphMgr-dotnet-Trio als Modell, packs/dotnet/README.md). Das
Gate erkennt die dotnet-Projekte an der Wurzel des Repositorys (die dead-code-
Erkennungsmarker): die Lösungen (*.sln, *.slnx), sonst die Projekte (*.csproj). Ein
Repository ohne Marker hat kein dotnet-Projekt; das Gate besteht mit einer informationalen
Zeile (das dead-code-"no language"-Muster). Für jeden Anker führt es das Locked-Restore aus
(`dotnet restore --locked-mode <anchor>`; die Lock-Datei packages.lock.json ist committet
- das GraphMgr-Modell), dann `dotnet build <anchor> -c Release --no-restore
/warnaserror`: Release-Konfiguration, Warnungen als Fehler (Directory.Build.props kann
TreatWarningsAsErrors setzen, der Schalter macht das Gate eigenständig).

Die Toolchain ist das .NET-SDK aus global.json (das dotnet-Paket dokumentiert sie; die
Setup-Action eines konsumierenden Repositorys installiert sie).

## Command

```text
just build-dotnet
```

Das Rezept startet das Gate-Skript `tools/gates/build_dotnet.py` mit `uv run --frozen
python`.

## Parameters

Über das Rezept keine. Das Skript akzeptiert `--root DIR` (die Tests verwenden
Fixture-Bäume und zur Laufzeit gebaute Scratch-Repositories).

## Exit codes

Der Haus-Vertrag 0/1/2.

- 0: die Projekte bauen in Release mit 0 Warnungen (oder das Repository hat kein
  dotnet-Projekt - das Gate besteht leerlaufend mit einer informationalen Zeile).
- 1: ein Befund - der Build scheitert oder eine Warnung wurde zum Fehler.
- 2: ein operationeller Fehler - dotnet fehlt, ein fehlgeschlagenes Locked-Restore.

## Findings and fix

Den Build-Fehler oder die Warnung reparieren, die der Build meldet; der
Warnungen-als-Fehler-Schalter macht jede Compiler-Warnung zum Stopp. Ein Repository ohne
dotnet-Projekt besteht leerlaufend - das Gate ist für ein konsumierendes Repository, das
eines trägt.

## CI job mapping

Der CI-Job `build-dotnet` führt `just build-dotnet` mit einem Timeout von 15 Minuten aus;
die Job-ID ist der Rezeptname. Der Job gehört zu ci.yml; er besteht leerlaufend in einem
Repository ohne dotnet-Projekt.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Aktualisierungen

<!-- Neuester Eintrag zuerst -- neue Einträge direkt unter diesem Kommentar einfügen. -->

### 2026-12-29 08:29:54.927+00:00 - Erstellt

Das Rezept-TXT des `build-dotnet`-Gates (feat-6, REQ-007): Zweck, Befehl, Parameter, Exit-Codes, Befund-Interpretation und Fix, CI-Job-Zuordnung.
