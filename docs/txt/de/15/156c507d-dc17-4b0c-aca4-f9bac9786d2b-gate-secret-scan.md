---
classification: null
created: '2026-12-27T20:41:06.668+01:00'
id: 156c507d-dc17-4b0c-aca4-f9bac9786d2b
status: draft
type: txt
updated: '2026-12-28T06:45:40.985+01:00'
version: 1.0.0
---

# Gate secret-scan

Zweck: kein Secret (Token, Schlüssel, Passwort) in einem Commit der git-Historie (feat-1,
REQ-005; feat-4, REQ-001). betterleaks v2 durchsucht jeden Commit der Historie
(`betterleaks git`) im gepinnten BETTERLEAKS_IMAGE-Container von tools/versions.env, ohne
Netzwerk, nur im Erkennungsmodus: --redact gibt die Befunde geschwärzt aus, und
--exit-code 1 endet mit ungleich 0 bei einem Befund; -v/--validate und -a/--analyze würden
die Zugangsdaten gegen Anbieter-APIs prüfen und werden nie verwendet. Dieses Repository
führt keine Scanner-Konfiguration aus, daher gelten die eingebetteten Standardregeln. Das
Repository wird schreibgeschützt eingebunden; in einem git-Worktree wird das gemeinsame
git-Verzeichnis am gleichen Pfad eingebunden, damit die gesamte Historie durchlaufen wird.
CI muss die gesamte Historie auschecken (fetch-depth: 0) - ein flacher Klon würde Commits
verbergen.

## Command

```text
just secret-scan
```

Das Rezept startet das Gate-Skript `tools/gates/secret_scan.py` mit `uv run --frozen python`.

## Parameters

Über das Rezept keine. Das Skript akzeptiert `--root DIR` (die Tests bauen
Scratch-Repositories zur Laufzeit ausserhalb des Arbeitsbaums).

## Exit codes

- 0: keine Leaks gefunden.
- 1: betterleaks hat mindestens ein Secret in der Historie gefunden; die Ausgabe ist
  geschwärzt und nennt die Regel, den Dateipfad und den Commit.
- 2: das Gate kann nicht entscheiden - Docker oder der gepinnte Container fehlt oder das
  Repository kann nicht gelesen werden.

## Findings and fix

Ein Befund nennt die Regel, den Dateipfad und den Commit, der den Treffer gebracht hat; den
Treffer von Hand verifizieren. Ein echtes Secret muss rotiert UND aus der Historie entfernt
werden - der Befund lebt im Commit, ein neuer Commit behebt ihn also nicht: einen nur-lokalen
Commit amendieren oder rebasen oder die Historie für einen gepushten filtern. Ein Beispiel-
oder Test-Literal, das keine echten Zugangsdaten sind, wird aus aneinandergehängten
Fragmenten zusammengesetzt, sodass der Scanner keinen Treffer meldet (das Muster aus
tests/test_secret_scan.py). Das Gate wird nie durch Hinzufügen einer Scanner-Konfiguration
zum Schweigen gebracht, ohne einen Eigentümer-Entscheid.

## CI job mapping

Der CI-Job `secret-scan` führt `just secret-scan` mit fetch-depth 0 und einem Timeout von
20 Minuten aus; die Job-ID ist der Rezeptname. Der Job gehört zur verpflichtenden
Gate-Menge.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Aktualisierungen

<!-- Neuester Eintrag zuerst -- neue Einträge direkt unter diesem Kommentar einfügen. -->

### 2026-12-27 19:31:00.000+00:00 - Erstellt

Das Rezept-TXT des `secret-scan`-Gates (feat-4, REQ-002): Zweck, Befehl, Parameter, Exit-Codes, Befund-Interpretation und Fix, CI-Job-Zuordnung.
