---
classification: null
created: '2026-12-29T09:31:53.670+01:00'
id: 3a84f413-fd5c-42d6-b35d-cc63022ae960
status: draft
type: txt
updated: '2026-12-31T23:53:16.877+01:00'
version: 1.0.0
---

# Gate coverage-dotnet

Zweck: der Abdeckungsbericht des dotnet-Pakets mit coverlet, REPORT-FIRST (feat-6-gate-
improvement-1-2-0, task 150.100; REQ-008; das SpecMgrDemo-Report-First-Modell,
packs/dotnet/README.md). Das Gate erkennt die dotnet-Projekte an der Wurzel des Repositorys
(die dead-code-Erkennungsmarker): die Lösungen (*.sln, *.slnx), sonst die Projekte (*.csproj).
Ein Repository ohne Marker hat kein dotnet-Projekt; das Gate besteht mit einer informationalen
Zeile (das dead-code-"no language"-Muster). Für jeden Anker führt es das Locked-Restore aus
(`dotnet restore --locked-mode <anchor>`; die Lock-Datei packages.lock.json ist committet -
das GraphMgr-Modell), dann die Tests mit dem coverlet-Collector: `dotnet test <anchor> -c
Release --no-restore --collect:XPlat Code Coverage`. Die Testprojekte tragen
coverlet.collector (die SDK-Templates binden ihn standardmässig ein; die Version ist die des
Repositorys - das dotnet-Paket pinnt seine NuGet-Referenzen in der csproj). Die Suite muss
grün sein: eine rote Suite stoppt das Gate (Exit-Code 1). Es erstellt den Bericht (das
Lieferergebnis): die coverage.cobertura.xml-Dateien unter TestResults/ (die Collector-
Ausgabe; das konsumierende Repository hält den Ordner ausser git) und gibt die Zeilen-
Abdeckung jedes Berichts und den Aggregate aus.

REPORT-FIRST (der Plan, REQ-008): kein Schwellenwert bei der Adoption. Ein konsumierendes
Repository setzt den Schwellenwert aus seiner gemessenen Basislinie: eine Zeile
`dotnet <Prozent>` in tools/coverage/thresholds.txt; mit einem Schwellenwert scheitert
das Gate (Exit-Code 1), wenn die gemessene Zeilen-Abdeckung darunter liegt. Ohne eine Zeile
erstellt das Gate den Bericht und besteht.

## Command

```text
just coverage-dotnet
```

Das Rezept startet das Gate-Skript `tools/gates/coverage_dotnet.py` mit `uv run --frozen
python`.

## Parameters

Über das Rezept keine. Das Skript akzeptiert `--root DIR` (die Tests verwenden
Fixture-Bäume und zur Laufzeit gebaute Scratch-Repositories).

## Exit codes

Der Haus-Vertrag 0/1/2.

- 0: der Bericht ist erstellt (die Suite ist grün; der Schwellenwert ist erfüllt oder es
  ist kein Schwellenwert gesetzt - report-first bei der Adoption).
- 1: ein Befund - die Suite ist rot oder die Abdeckung liegt unter dem konfigurierten
  Schwellenwert.
- 2: ein operationeller Fehler - dotnet fehlt, ein fehlgeschlagenes Locked-Restore, kein
  Abdeckungsbericht erstellt, eine falsche thresholds-Datei.

## Findings and fix

Eine rote Suite: die scheiternden Tests reparieren. Eine Abdeckung unter dem Schwellenwert:
die Abdeckung erhöhen oder die Schwellenwert-Zeile in tools/coverage/thresholds.txt senken
(eine Eigentümer-Entscheidung, gesetzt aus der gemessenen Basislinie). Ohne eine
Schwellenwert-Zeile meldet das Gate nur.

## CI job mapping

Der CI-Job `coverage-dotnet` führt `just coverage-dotnet` mit einem Timeout von 15 Minuten
aus; die Job-ID ist der Rezeptname. Der Job gehört zu ci.yml; er besteht leerlaufend in
einem Repository ohne dotnet-Projekt.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Aktualisierungen

<!-- Neuester Eintrag zuerst -- neue Einträge direkt unter diesem Kommentar einfügen. -->

### 2026-12-29 08:29:54.927+00:00 - Erstellt

Das Rezept-TXT des `coverage-dotnet`-Gates (feat-6, REQ-008): Zweck, Befehl, Parameter, Exit-Codes, Befund-Interpretation und Fix, CI-Job-Zuordnung.
