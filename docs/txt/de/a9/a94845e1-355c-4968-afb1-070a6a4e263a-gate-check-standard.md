---
classification: null
created: '2026-12-27T20:41:06.754+01:00'
id: a94845e1-355c-4968-afb1-070a6a4e263a
status: draft
type: txt
updated: '2026-12-27T20:43:11.117+01:00'
version: 1.0.0
---

# Gate check-standard

Zweck: die kopierten Standard-Dateien stimmen mit dem vendierten Manifest überein (feat-1,
REQ-006; der Marker). biz.dfch.CiGateCi veröffentlicht pro Release-Tag ein Manifest mit dem
sha256 jeder Datei, die ein Adoptierer kopiert. Ein konsumierendes Repository vendiert
dieses Manifest (tools/standard-manifest.json), pinnt seinen sha256 in
tools/standard.env und listet akzeptierte Abweichungen in tools/standard-deviations.txt.
Dieses Gate prüft die lokalen Kopien gegen das vendierte Manifest, offline (kein Netzwerk,
kein Token): der sha256 des vendierten Manifests gleich dem Pin (sonst schlägt ein
veraltetes oder manipuliertes Manifest fehl); jede Datei des Manifests ist vorhanden und
ihr sha256 stimmt überein; gelistete Drift in der Abweichungen-Baseline wird akzeptiert
(warnt); nicht gelistete Drift schlägt fehl; ein Baseline-Eintrag ohne weitere Drift ist
eine veraltete-Abweichungswarnung (entfernen). Das Manifest deckt nur Maschinen-Dateien ab
- die SOP darf pro Projekt frei kopiert und geändert werden.

## Command

```text
just check-standard
```

Das Rezept startet das Gate-Skript `tools/gates/check_standard.py` mit `uv run --frozen python`.

## Parameters

Über das Rezept keine. Das Skript akzeptiert `--root DIR` (die Fixture-Tests nutzen es).

## Exit codes

- 0: keine ungelistete Drift (akzeptierte Abweichungen und veraltete-Abweichungswarnungen
  dürfen gedruckt werden).
- 1: ungelistete Drift, eine fehlende Datei oder ein Manifest, dessen sha256 vom Pin
  abweicht.
- 2: das Gate kann nicht entscheiden - standard.env, das Manifest oder die
  Abweichungsdatei fehlt oder ist unlesbar.

## Findings and fix

Eine geänderte oder fehlende Datei: sie aus der adoptierten Standard-Version
wiederherstellen oder die akzeptierte Abweichung in tools/standard-deviations.txt dokumentieren
(ein Pfad pro Zeile oder `path: reason`), wenn die Abweichung absichtlich ist. Ein
veralteter Manifest-Pin: `just make-manifest --write` druckt den neuen
STANDARD_MANIFEST_SHA256 - ihn in tools/standard.env eintragen (das release-Rezept tut das
beim Taggen). Ein veralteter Abweichungs-Eintrag: ihn aus der Baseline entfernen.

## CI job mapping

Der CI-Job `check-standard` führt `just check-standard` aus; die Job-ID ist der Rezeptname.
Der Job gehört zur verpflichtenden Gate-Menge.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- SOP acf6bf2c-3863-4884-b951-fc65b509c10d: Adopting the CI Gate Standard

## Aktualisierungen

<!-- Neuester Eintrag zuerst -- neue Einträge direkt unter diesem Kommentar einfügen. -->

### 2026-12-27 19:31:00.000+00:00 - Erstellt

Das Rezept-TXT des `check-standard`-Gates (feat-4, REQ-002): Zweck, Befehl, Parameter, Exit-Codes, Befund-Interpretation und Fix, CI-Job-Zuordnung.
