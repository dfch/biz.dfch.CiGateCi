---
classification: null
created: '2026-12-27T20:40:54.938+01:00'
id: 2eff1f9b-f17c-4195-904f-32a51edd9ba8
status: draft
type: txt
updated: '2026-12-27T20:40:54.938+01:00'
version: 1.0.0
---

# Gate check-sudo

Zweck: kein Skript des Projekts führt einen Befehl mit sudo aus (feat-1, REQ-005) - ein
Gate oder ein Rezept muss mit den Rechten des Benutzers funktionieren, lokal und in CI.
Ohne Argumente prüft das Gate die getrackten und nicht von git ignorierten Dateien von
tools/, .github/, .specmgr/feat/*/bin/ und die justfile; die Fixture-Ordner (sie nutzen
sudo absichtlich) und das Gate selbst (es nennt den Befehl) sind ausgeschlossen. Ein
Befund ist das Wort sudo am Anfang eines Befehls, in einer Zeile, die keine Kommentarzeile
ist.

## Command

```text
just check-sudo
```

Das Rezept startet das Gate-Skript `tools/gates/check_sudo.py` mit `uv run --frozen python`.

## Parameters

Über das Rezept keine. Mit Argumenten prüft das Skript nur die angegebenen Dateien (die
Tests nutzen das).

## Exit codes

- 0: kein sudo-Aufruf gefunden.
- 1: mindestens eine Zeile führt einen Befehl mit sudo aus; der Befund nennt die Datei und
  die Zeile.
- 2: das Gate kann nicht entscheiden - eine geprüfte Datei kann nicht gelesen werden.

## Findings and fix

Das sudo aus der genannten Zeile entfernen: den Befehl mit den Rechten des Benutzers
ausführen, was die Regel ist, die das Gate erzwingt. Ein Treffer innerhalb eines Kommentars
oder innerhalb der Fixtures ist kein Befund; ein Befund auf einem liveen Skript ist ein
Designfehler, kein Unterdrückungskandidat.

## CI job mapping

Der CI-Job `check-sudo` führt `just check-sudo` aus; die Job-ID ist der Rezeptname. Der Job
gehört zur verpflichtenden Gate-Menge.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard

## Aktualisierungen

<!-- Neuester Eintrag zuerst -- neue Einträge direkt unter diesem Kommentar einfügen. -->

### 2026-12-27 19:31:00.000+00:00 - Erstellt

Das Rezept-TXT des `check-sudo`-Gates (feat-4, REQ-002): Zweck, Befehl, Parameter, Exit-Codes, Befund-Interpretation und Fix, CI-Job-Zuordnung.
