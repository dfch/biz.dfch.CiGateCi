---
classification: null
created: '2026-12-28T06:34:03.376+01:00'
id: b890f876-3b8c-4bb8-a4fd-4a1718f68f89
status: draft
type: txt
updated: '2026-12-28T06:34:05.172+01:00'
version: 1.0.0
---

# Gate check-translation-coverage

Zweck: jedes EN-Dokument hat eine Variante in jeder verpflichtenden Sprache, und es gibt
keine verwaiste Variante (feat-4, REQ-009; Entscheidungen D19, D21). Die verpflichtende
Menge ist die Repository-Konfiguration tools/translation-languages.txt - ein ISO-Code pro
Zeile, die Konfiguration des Repositorys, nicht manifest-abgedeckt, derselbe Status wie
versions.env. Das Gate listet die EN-Dokumente und die Varianten jeder unter docs/
entdeckten Sprache auf (reine git-Enumeration, keine specmgr-Abhängigkeit, kein
Tool-Prozess irgendeiner Art) und warnt, wenn einem EN-Dokument eine Variante in einer
verpflichtenden Sprache fehlt, und wenn eine verwaiste Variante - eine Variante, deren
(type, id) keine EN-Quelle hat - in einer beliebigen Sprache existiert.

## Command

```text
just check-translation-coverage
just check-translation-coverage --strict
```

Das Rezept startet das Gate-Skript `tools/gates/check_translation_coverage.py` mit `uv run --frozen python`.

## Parameters

`*args`, weitergereicht an das Skript: `--strict` (Exit 1 bei einem beliebigen Befund
statt Warnung) und `--root DIR` (die Fixture-Tests richten die Enumeration auf einen
Fixture-Baum aus; Konfiguration und Dokumente werden aus dieser Wurzel gelesen).

## Exit codes

- 0: der WARN-Modus abgeschlossen - mit oder ohne WARN-Zeilen (der Standard; der CI-Job
  führt das einfache Rezept aus, weil check-workflows Argumente in run-Schritten verbietet).
- 1: --strict und mindestens ein Befund (eine fehlende verpflichtende Variante, eine
  verwaiste Variante, ein doppeltes Dokument).
- 2: ein Betriebsfehler - die Konfiguration fehlt oder ist unlesbar, eine Konfigurationszeile
  hat die falsche Form, oder es gibt kein EN-Dokument unter docs/ (ein Gate, das nichts
  prüft, schützt nichts).

## Findings and fix

Die WARN-Zeilen nennen das Dokument und die Art: eine fehlende verpflichtende Variante (ein
EN-Dokument ohne seine Variante in einer der verpflichtenden Sprachen), eine verwaiste
Variante (eine Variante, deren (type, id) keine EN-Quelle hat, in einer beliebigen Sprache
- die Enumeration erfasst jede Sprache) oder ein doppeltes Dokument (das erste gewinnt).
Der Fix: die fehlende Variante über das specmgr-MCP erstellen, sie neu synchronisieren,
wenn sich die EN-Quelle ändert, die verwaiste entfernen - dann erneut ausführen.
`--strict` macht aus den WARN-Zeilen einen blockierenden Fehler.

## CI job mapping

Der CI-Job `check-translation-coverage` führt das einfache Rezept
`just check-translation-coverage` aus (ohne Argumente); die WARN-Zeilen sind im Job-Log
sichtbar, ohne den Job fehlschlagen zu lassen (Entscheidung D19).

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Aktualisierungen

<!-- Neuester Eintrag zuerst -- neue Einträge direkt unter diesem Kommentar einfügen. -->

### 2026-12-28 05:33:30.000+00:00 - Erstellt

Das Rezept-TXT des `check-translation-coverage`-Gates (feat-4, REQ-002; Entscheidung D21,
die Aufteilung des ursprünglichen check-translations-Gates): Zweck, Befehl, Parameter,
Exit-Codes, Befund-Interpretation und Fix, CI-Job-Zuordnung.
