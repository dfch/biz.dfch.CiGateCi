---
classification: null
created: '2026-12-27T20:41:22.332+01:00'
id: fea671ae-d6fe-4308-b01a-ee3470f8d060
status: draft
type: txt
updated: '2026-12-28T06:45:57.236+01:00'
version: 1.0.0
---

# Rezept make-readme

Zweck: README.md, README.de.md und README.fr.md bauen - byte-identische Vollkopien
(Frontmatter, Body und Updates inklusive; keine Transformation, Entscheidung D18) der
en/de/fr-Varianten des README-TXT (feat-4, REQ-004). Das README-TXT einer Sprache wird über
das stabile Marker-Token der Konvention in seinem do-not-edit-HTML-Kommentar gefunden (der
_lib.readme_sources-Scan): genau eine Datei pro Sprache darf es tragen, unter
docs/txt/{en,de,fr}. Es ist ein Bauschritt, kein Gate; das check-readme-Gate beaufsichtigt
das Ergebnis in CI.

## Command

```text
just make-readme
```

Das Rezept startet das Bauskript `tools/gates/make_readme.py` mit `uv run --frozen python`.

## Parameters

Über das Rezept keine. Das Skript akzeptiert `--root DIR` (die Fixture-Tests nutzen es).

## Exit codes

- 0: jede Variantendatei existiert und wurde kopiert.
- 1: ein Variante-TXT fehlt oder ist mehrdeutig (keine Marker-Datei oder mehr als eine -
  die Quelle kann nicht aufgelöst werden); der Report nennt die Sprache.
- 2: das Rezept selbst scheitert (ein falsches Argument, ein nicht beschreibbares Ziel).

## Findings and fix

Kein Gate - ein scheiternder Bau ist ein Betriebsfehler: Exit 1 heisst, das README-TXT der
genannten Sprache fehlt (es erstellen, mit dem Marker-Token genau einmal) oder ist doppelt
(das Doppelte entfernen); Exit 2 heisst, der Zielordner oder die Argumente sind falsch. Nach
einem erfolgreichen Bau `just check-readme` ausführen, um zu bestätigen, dass die Kopien
byte-identisch übereinstimmen.

## CI job mapping

Kein CI-Job - Eigentümer-Lauf/lokaler Bauschritt. Die READMEs sind committete Artefakte;
die CI beaufsichtigt sie mit check-readme und baut sie nie neu.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard

## Aktualisierungen

<!-- Neuester Eintrag zuerst -- neue Einträge direkt unter diesem Kommentar einfügen. -->

### 2026-12-27 19:31:00.000+00:00 - Erstellt

Das Rezept-TXT des `make-readme`-Rezept (feat-4, REQ-002): Zweck, Befehl, Parameter, Exit-Codes, Befund-Interpretation und Fix, CI-Job-Zuordnung.
