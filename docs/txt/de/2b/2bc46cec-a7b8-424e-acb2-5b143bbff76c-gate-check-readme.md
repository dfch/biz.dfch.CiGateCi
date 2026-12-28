---
classification: null
created: '2026-12-27T20:41:16.150+01:00'
id: 2bc46cec-a7b8-424e-acb2-5b143bbff76c
status: draft
type: txt
updated: '2026-12-28T06:45:56.681+01:00'
version: 1.0.0
---

# Gate check-readme

Zweck: die generierten READMEs stimmen byte-identisch mit ihren README-TXT-Varianten überein
(feat-4, REQ-004; Entscheidung D18). Der README-Inhalt lebt in einem SpecMgr-TXT pro
Sprache; der make-readme-Bau kopiert jede Variante byte-identisch - Frontmatter, Body und
Updates inklusive, keine Transformation - nach README.md (en), README.de.md (de) und
README.fr.md (fr). Dieses Gate vergleicht die Bytes jeder Kopie mit ihrer Quelle: ein
generiertes README, das von seinem TXT abweicht (oder fehlt), bricht die Regel "das README
ist das Dokument minus nichts", auf der der byte-identische Bau ruht. Das README-TXT einer
Sprache wird über das stabile Marker-Token der Konvention in seinem do-not-edit-HTML-Kommentar gefunden (der _lib.readme_sources-Scan): genau eine Datei pro Sprache darf es
tragen, unter docs/txt/{en,de,fr}.

## Command

```text
just check-readme
```

Das Rezept startet das Gate-Skript `tools/gates/check_readme.py` mit `uv run --frozen python`.

## Parameters

Über das Rezept keine. Das Skript akzeptiert `--root DIR` (die Fixture-Tests nutzen es).

## Exit codes

- 0: alle drei READMEs stimmen byte-identisch mit ihren Varianten überein.
- 1: eine Abweichung oder eine fehlende Kopie; der Report nennt die Datei.
- 2: ein Quell-TXT kann nicht gelesen werden - keine Marker-Datei oder mehr als eine pro
  Sprache (eine mehrdeutige Quelle kann nicht verglichen werden) oder eine unlesbare Datei.

## Findings and fix

Ein abweichendes README: die Kopie nicht bearbeiten - das README-TXT bearbeiten und
`just make-readme` ausführen (der Bau ist eine byte-identische Vollkopie; eine
handbearbeitete Kopie ist der Verstoss, den das Gate fangen soll). Exit 2: den Quell-Marker
beheben - genau eine Datei pro Sprache trägt das Marker-Token, und kein anderes Dokument
trägt es.

## CI job mapping

Der CI-Job `check-readme` führt `just check-readme` aus; die Job-ID ist der Rezeptname. Der
Job wurde mit dem README-Mechanismus hinzugefügt (feat-4); die verpflichtende Gate-Menge
bleibt unverändert.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard

## Aktualisierungen

<!-- Neuester Eintrag zuerst -- neue Einträge direkt unter diesem Kommentar einfügen. -->

### 2026-12-27 19:31:00.000+00:00 - Erstellt

Das Rezept-TXT des `check-readme`-Gates (feat-4, REQ-002): Zweck, Befehl, Parameter, Exit-Codes, Befund-Interpretation und Fix, CI-Job-Zuordnung.
