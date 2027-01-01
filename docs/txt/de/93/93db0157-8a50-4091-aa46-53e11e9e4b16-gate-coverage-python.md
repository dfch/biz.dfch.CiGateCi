---
classification: null
created: '2026-12-29T09:31:53.475+01:00'
id: 93db0157-8a50-4091-aa46-53e11e9e4b16
status: draft
type: txt
updated: '2026-12-29T22:01:01.691+01:00'
version: 1.0.0
---

# Gate coverage-python

Zweck: der Abdeckungsbericht des python-Pakets, REPORT-FIRST (feat-6-gate-improvement-1-2-0,
task 150.100; REQ-008; das SpecMgrDemo-Report-First-Modell, packs/python/README.md). Das
Gate erkennt das python-Projekt an der Wurzel des Repositorys (die dead-code-
Erkennungsmarker): pyproject.toml oder uv.lock. Ein Repository ohne Marker hat kein
python-Projekt; das Gate besteht mit einer informationalen Zeile (das dead-code-"no
language"-Muster). Es führt die pytest-Suite des Repositorys unter coverage.py aus
(COVERAGE_VERSION von tools/versions.env, die gepinnte Version: das Gate führt
`uv run --frozen --with coverage==<version>` in der Projektumgebung aus - eine gepinnte
Tool-Version, die uv ausführt, KEIN uvx (das vulture-Muster pinnt einen uvx-Aufruf) -
damit die eigene gepinnte pytest des Repositorys darunter läuft). Die Suite muss grün sein:
eine rote
Suite stoppt das Gate (Exit-Code 1). Es erstellt den Bericht (das Lieferergebnis):
build/coverage/coverage.json (die Zahlen, die der Schwellenwert liest), build/coverage/html/
(der HTML-Bericht) und die Terminal-Zahlen auf der Konsole.

REPORT-FIRST (der Plan, REQ-008): kein Schwellenwert bei der Adoption. Ein konsumierendes
Repository setzt den Schwellenwert aus seiner gemessenen Basislinie: eine Zeile
`python <Prozent>` in tools/coverage/thresholds.txt; mit einem Schwellenwert scheitert
das Gate (Exit-Code 1), wenn die gemessene Zeilen-Abdeckung darunter liegt. Ohne eine Zeile
erstellt das Gate den Bericht und besteht.

## Command

```text
just coverage-python
```

Das Rezept startet das Gate-Skript `tools/gates/coverage_python.py` mit `uv run --frozen
python`.

## Parameters

Über das Rezept keine. Das Skript akzeptiert `--root DIR` (die Tests verwenden
Fixture-Bäume und zur Laufzeit gebaute Scratch-Repositories).

## Exit codes

Der Haus-Vertrag 0/1/2.

- 0: der Bericht ist erstellt (die Suite ist grün; der Schwellenwert ist erfüllt oder es
  ist kein Schwellenwert gesetzt - report-first bei der Adoption).
- 1: ein Befund - die Suite ist rot oder die Abdeckung liegt unter dem konfigurierten
  Schwellenwert.
- 2: ein operationeller Fehler - pytest fehlt, coverage.py fehlt, der Bericht wurde nicht
  erstellt, eine falsche thresholds-Datei.

## Findings and fix

Eine rote Suite: die scheiternden Tests reparieren. Eine Abdeckung unter dem
Schwellenwert: die Abdeckung erhöhen oder die Schwellenwert-Zeile in
tools/coverage/thresholds.txt senken (eine Eigentümer-Entscheidung, gesetzt aus der
gemessenen Basislinie). Ohne eine Schwellenwert-Zeile meldet das Gate nur.

## CI job mapping

Der CI-Job `coverage-python` führt `just coverage-python` mit einem Timeout von 20 Minuten
aus; die Job-ID ist der Rezeptname. Der Job gehört zu ci.yml; dieses Repository trägt
pyproject.toml, das Gate läuft hier.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Aktualisierungen

<!-- Neuester Eintrag zuerst -- neue Einträge direkt unter diesem Kommentar einfügen. -->

### 2026-12-29 20:58:59.745+00:00 - Der coverage.py-Mechanismus präzise benannt

Der Zweck-Text sprach vom "vulture-Muster: das Gate führt `uv run --with` aus" (feat-6-
Re-Review-Fix-Runde, Punkt 2 - Vervollständigung der D34-Sweep): das Gate führt
`uv run --frozen --with coverage==<version>` in der Projektumgebung aus - eine gepinnte
Tool-Version, die uv ausführt, KEIN uvx (das vulture-Muster pinnt einen uvx-Aufruf). Der
versions.env-Kommentar, das coverage_python.py-Docstring und der Print, der
check_pins.py-Kommentar, das CI-Tool-Versionen-TXT und das python-Pack-README benennen
den Mechanismus präzise (Entscheidung D34, in dieser Runde vervollständigt).

### 2026-12-29 08:29:54.927+00:00 - Erstellt

Das Rezept-TXT des `coverage-python`-Gates (feat-6, REQ-008): Zweck, Befehl, Parameter, Exit-Codes, Befund-Interpretation und Fix, CI-Job-Zuordnung.
