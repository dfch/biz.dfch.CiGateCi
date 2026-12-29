---
classification: null
created: '2026-12-29T09:31:29.197+01:00'
id: 59eb49d8-49ba-4661-935f-487da67b55e2
status: draft
type: txt
updated: '2026-12-29T09:31:29.197+01:00'
version: 1.0.0
---

# Recipe render-diagrams

Zweck: der Builder des diagrams-Gates (feat-6-gate-improvement-1-2-0, task 140.100;
REQ-005; das GraphMgr- und SpecVwr-Präzedenz): `just render-diagrams` startet das
Gate-Skript `tools/gates/diagrams.py` mit `--render` - es rendert jede diagrams/**/*.puml-
Quelle OFFLINE im digest-gepinnten PlantUML-Container (PLANTUML_IMAGE von
tools/versions.env) neu, schreibt die SVGs und entfernt die verwaisten SVGs (ein committetes
SVG ohne *.puml-Quelle). Es ist KEIN Gate und hat keinen eigenen CI-Job: es ändert den
Arbeitsbaum; das diagrams-Gate vergleicht (das Gate ändert nie eine Datei).

## Command

```text
just render-diagrams
```

Das Rezept startet den Builder `tools/gates/diagrams.py --render` mit `uv run --frozen
python`.

## Parameters

Über das Rezept keine. Das Skript akzeptiert `--root DIR` (die Tests verwenden
Fixture-Bäume und zur Laufzeit gebaute Scratch-Repositories).

## Exit codes

- 0: die SVGs sind geschrieben und die verwaisten SVGs entfernt (oder das Repository hat
  keine Diagramme - der Builder hat nichts zu tun).
- 1: wird nicht verwendet - der Builder hat keinen Befund-Zustand.
- 2: ein operationeller Fehler - der Pin fehlt, Docker fehlt, ein Render ist
  fehlgeschlagen.

## Findings and fix

Der Builder meldet, was er getan hat (die gerenderten und entfernten Dateien). Danach: die
SVGs committen und `just diagrams` erneut ausführen - das Gate muss bestehen (es vergleicht
die committeten Bytes mit dem Render).

## CI job mapping

Kein eigener CI-Job - der Builder des diagrams-Gates (das GraphMgr- und SpecVwr-Präzedenz:
ein Skript, das --render-Flag; Gate und Builder teilen einen Code-Pfad).

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Aktualisierungen

<!-- Neuester Eintrag zuerst -- neue Einträge direkt unter diesem Kommentar einfügen. -->

### 2026-12-29 08:29:54.927+00:00 - Erstellt

Das Rezept-TXT des `render-diagrams`-Builders (feat-6, REQ-005): Zweck, Befehl, Parameter, Exit-Codes, Befund-Interpretation und Fix, CI-Job-Zuordnung.
