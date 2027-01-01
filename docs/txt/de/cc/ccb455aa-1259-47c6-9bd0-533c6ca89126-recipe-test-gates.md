---
classification: null
created: '2026-12-27T20:41:16.225+01:00'
id: ccb455aa-1259-47c6-9bd0-533c6ca89126
status: draft
type: txt
updated: '2026-12-28T06:45:57.140+01:00'
version: 1.0.0
---

# Rezept test-gates

Zweck: die Gate-Suite - jedes eigene Gate besteht auf guten und scheitert auf schlechten
Beispielen (pytest über tests/, mit den Fixture-Bäumen unter tests/fixtures/), damit ein
defektes Gate das Repository schlägt, dem es gehört. Die Suite trägt auch die Wrapper-Tests
und die Scratch-Repository-Tests; die Docker- und uvx-Prüfungen überspringen, wenn ihr Tool
fehlt, was die Offline-Suite intakt hält.

## Command

```text
just test-gates
```

## Parameters

Keine - das Rezept führt den festen pytest-Aufruf aus (`uv run --frozen pytest`);
pytest-Argumente werden nicht weitergereicht.

## Exit codes

- 0: jeder Test besteht.
- 1: mindestens ein Test schlägt fehl (der eigene Exit-Code von pytest).
- Ungleich 0 auch, wenn die gesperrte Umgebung nicht starten kann (ein Betriebsfehler von
  uv/pytest).

## Findings and fix

Der fehlgeschlagene Test nennt das Gate-Verhalten, das gebrochen ist: das Gate-Skript (oder
die Fixture, die der Test antreibt) beheben und `just test-gates` erneut ausführen. Ein
Test, der auf einem Rechner fehlschlägt, auf einem anderen aber nicht, zeigt auf eine
Prüfung, die ausserhalb von Docker oder uvx anders reagiert - die Skip-Marker prüfen, bevor
der Test geändert wird.

## CI job mapping

Der CI-Job `test-gates` führt `just test-gates` mit einem Timeout von 20 Minuten aus; die
Job-ID ist der Rezeptname. Die SOP nennt den Job für die Repositories, die eigene Gates
tragen (Step 5).

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard

## Aktualisierungen

<!-- Neuester Eintrag zuerst -- neue Einträge direkt unter diesem Kommentar einfügen. -->

### 2026-12-27 19:31:00.000+00:00 - Erstellt

Das Rezept-TXT des `test-gates`-Rezept (feat-4, REQ-002): Zweck, Befehl, Parameter, Exit-Codes, Befund-Interpretation und Fix, CI-Job-Zuordnung.
