---
classification: null
created: '2026-12-28T06:33:56.203+01:00'
id: 10c22903-2e00-4a76-858f-6311a6dd61f1
status: draft
type: txt
updated: '2026-12-28T06:33:56.203+01:00'
version: 1.0.0
---

# Gate check-translation-drift

Zweck: die Dokument-Varianten haben keine Drift und keine Veraltung (feat-4, REQ-006;
Entscheidungen D19, D21). Das Gate entdeckt die Variantensprachen unter docs/ dynamisch -
die Sprachpfadkomponenten in ISO-639-1-Form, en ausgeschlossen - listet die EN-Dokumente
und die Varianten jeder entdeckten Sprache auf und ruft dann das specmgr-Tool
check_translation_drift für jedes vollständige (type, id, language)-Paar auf - alle Paare
in einem einzigen uvx-Prozess, SPECMGR_VERSION zur Laufzeit aus tools/versions.env
gelesen, niemals hartcodiert. Ein Paar mit einer Lücke wird stillschweigend übersprungen:
die Existenz ist Sache des Abdeckungs-Gates (check-translation-coverage, REQ-009). Eine
Sprache, für die das gepinnte specmgr keine Überschriften-Tabelle hat, ist ein
informatorischer Skip: das Gate prüft die Überschriften-Tabelle vor dem Tool-Aufruf, gibt
eine INFO-Zeile aus, und die Paare dieser Sprache werden übersprungen; der Skip zählt
niemals für --strict. Feat-Dokumente sind ausgeschlossen: sie sind immer Englisch und
liegen unter .specmgr/, nicht unter docs/.

## Command

```text
just check-translation-drift
just check-translation-drift --strict
```

Das Rezept startet das Gate-Skript `tools/gates/check_translation_drift.py` mit `uv run --frozen python`.

## Parameters

`*args`, weitergereicht an das Skript: `--strict` (Exit 1 bei einem beliebigen Befund
statt Warnung) und `--root DIR` (die Fixture-Tests richten die Enumeration und das
Drift-Tool auf einen Fixture-Baum aus; das Gate setzt SPECMGR_DOCS_DIR auf den docs-Ordner
der Wurzel, damit der gesamte Check der Naht folgt).

## Exit codes

- 0: der WARN-Modus abgeschlossen - mit oder ohne WARN-Zeilen (der Standard; der CI-Job
  führt das einfache Rezept aus, weil check-workflows Argumente in run-Schritten verbietet).
- 1: --strict und mindestens ein Befund (strukturelle Drift, Veraltung oder ein Fehler des
  Drift-Tools für ein Paar).
- 2: ein Betriebsfehler - das gepinnte specmgr kann nicht laufen, versions.env ist unlesbar
  oder es gibt kein EN-Dokument unter docs/ (ein Gate, das nichts prüft, schützt nichts).

## Findings and fix

Die WARN-Zeilen nennen das Dokumentenpaar und die Art: strukturelle Drift (fehlende,
zusätzliche, umgestellte oder nicht parsebare Abschnitte), Veraltung (das EN-updated ist
neuer als das der Variante) oder das Drift-Tool hat für das Paar einen Fehler geworfen.
Die INFO-Zeilen sind die informatorischen Skips: eine Sprache, für die das gepinnte
specmgr keine Überschriften-Tabelle hat - ihre Paare werden übersprungen und der Skip zählt
niemals für --strict. Der Fix: die gedriftete oder veraltete Variante aus der
aktualisierten EN-Quelle neu synchronisieren; eine nicht unterstützte Sprache braucht ihre
Überschriften-Tabelle in specmgr (oder die Sprache verlässt docs/). `--strict` macht aus
den WARN-Zeilen einen blockierenden Fehler.

## CI job mapping

Der CI-Job `check-translation-drift` führt das einfache Rezept
`just check-translation-drift` aus (ohne Argumente); die WARN-Zeilen sind im Job-Log
sichtbar, ohne den Job fehlschlagen zu lassen (Entscheidung D19).

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Aktualisierungen

<!-- Neuester Eintrag zuerst -- neue Einträge direkt unter diesem Kommentar einfügen. -->

### 2026-12-28 05:33:30.000+00:00 - Erstellt

Das Rezept-TXT des `check-translation-drift`-Gates (feat-4, REQ-002; Entscheidung D21,
die Aufteilung des ursprünglichen check-translations-Gates): Zweck, Befehl, Parameter,
Exit-Codes, Befund-Interpretation und Fix, CI-Job-Zuordnung.
