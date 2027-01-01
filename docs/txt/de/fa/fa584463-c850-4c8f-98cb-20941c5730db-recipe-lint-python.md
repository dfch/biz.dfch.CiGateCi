---
classification: null
created: '2026-12-27T20:41:16.188+01:00'
id: fa584463-c850-4c8f-98cb-20941c5730db
status: draft
type: txt
updated: '2026-12-27T20:43:11.059+01:00'
version: 1.0.0
---

# Rezept lint-python

Zweck: die Python-Dateien bestehen ruff - die Formatprüfung (`ruff format --check .`) und den
Linter (`ruff check .`), beide auf der gesperrten Umgebung (`uv run --frozen`). Es ist ein
Lint-Schritt des Repositorys, kein Gate-Skript: das Rezept führt die Tools direkt aus.

## Command

```text
just lint-python
```

## Parameters

Keine.

## Exit codes

- 0: Format und Check sauber.
- 1: ruff meldet mindestens eine Format-Abweichung oder einen Lint-Befund (der eigene
  Exit-Code von ruff).
- Ungleich 0 auch, wenn die gepinnte Toolchain nicht starten kann (ein Betriebsfehler von
  uv/ruff).

## Findings and fix

Die Ausgabe nennt die Datei und die Regel: `uv run --frozen ruff format .` ausführen, um die
vom Formatter gewollte Formatierung anzuwenden, und die Check-Befunde beheben (oder sie mit
einem dokumentierten noqa unterdrücken, wo die Regel nicht passt); `just lint-python` bis
grün erneut ausführen.

## CI job mapping

Der CI-Job `lint-python` führt `just lint-python` nach der Setup-Action aus; die Job-ID ist
der Rezeptname.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Aktualisierungen

<!-- Neuester Eintrag zuerst -- neue Einträge direkt unter diesem Kommentar einfügen. -->

### 2026-12-27 19:31:00.000+00:00 - Erstellt

Das Rezept-TXT des `lint-python`-Rezept (feat-4, REQ-002): Zweck, Befehl, Parameter, Exit-Codes, Befund-Interpretation und Fix, CI-Job-Zuordnung.
