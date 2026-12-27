---
classification: null
created: '2026-12-27T20:41:16.034+01:00'
id: 57565437-3561-4255-bc47-fe58d61498b2
status: draft
type: txt
updated: '2026-12-27T20:43:11.032+01:00'
version: 1.0.0
---

# Gate check-translations

Zweck: die de/fr-Varianten jedes Dokuments haben keine Drift (feat-4, REQ-006;
Entscheidung D19). Das Gate listet die Dokumente unter docs/*/en/ und ihre de/fr-Varianten
auf (git-Pfade, getrackte und noch nicht committete Dateien gleichermaßen) und ruft dann das
specmgr-Tool check_translation_drift für jedes (type, id, language)-Paar auf - alle Paare in
einem einzigen uvx-Prozess, SPECMGR_VERSION zur Laufzeit aus tools/versions.env gelesen,
niemals hartcodiert. Das Drift-Tool wirft einen not-found-Fehler, wenn eine Seite fehlt,
daher meldet die eigene Enumeration des Gates fehlende Varianten und verwaiste Varianten
(eine Variante ohne EN-Quelle) als Abdeckungs-WARNs, ohne das Tool für sie aufzurufen.
Feat-Dokumente sind ausgeschlossen: sie sind immer Englisch und liegen unter .specmgr/, nicht
unter docs/.

## Command

```text
just check-translations
just check-translations --strict
```

Das Rezept startet das Gate-Skript `tools/gates/check_translations.py` mit `uv run --frozen python`.

## Parameters

`*args`, weitergereicht an das Skript: `--strict` (Exit 1 bei einem beliebigen Befund statt
Warnung) und `--root DIR` (die Fixture-Tests richten die Enumeration auf einen Fixture-Baum
aus; das Gate setzt SPECMGR_DOCS_DIR auf den docs-Ordner der Wurzel, damit der gesamte
Check der Naht folgt).

## Exit codes

- 0: der WARN-Modus abgeschlossen - mit oder ohne WARN-Zeilen (der Standard; der CI-Job
  führt das einfache Rezept aus, weil check-workflows Argumente in run-Schritten verbietet).
- 1: --strict und mindestens ein Befund (strukturelle Drift, Veraltung oder eine
  Abdeckungslücke).
- 2: ein Betriebsfehler - das gepinnte specmgr kann nicht laufen oder versions.env ist
  unlesbar.

## Findings and fix

Jeder Befund ist eine WARN-Zeile, die das Dokumentenpaar und die Art nennt: strukturelle
Drift (fehlende, zusätzliche, umgestellte oder nicht parsebare Abschnitte), Veraltung (das
EN-updated ist neuer als das der Variante) oder Abdeckung (eine fehlende Variante, eine
verwaiste Variante). Der Fix: die fehlende Variante erstellen, die veraltete aus der
aktualisierten EN-Quelle neu synchronisieren, die verwaiste entfernen - dann erneut
ausführen. `--strict` macht aus denselben Befunden einen blockierenden Fehler, sobald die
Übersetzungen vollständig sind.

## CI job mapping

Der CI-Job `check-translations` führt das einfache Rezept `just check-translations` aus
(ohne Argumente); die WARN-Zeilen sind im Job-Log sichtbar, ohne den Job fehlschlagen zu
lassen (Entscheidung D19).

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Aktualisierungen

<!-- Neuester Eintrag zuerst -- neue Einträge direkt unter diesem Kommentar einfügen. -->

### 2026-12-27 19:31:00.000+00:00 - Erstellt

Das Rezept-TXT des `check-translations`-Gates (feat-4, REQ-002): Zweck, Befehl, Parameter, Exit-Codes, Befund-Interpretation und Fix, CI-Job-Zuordnung.
