---
classification: null
created: '2026-12-27T20:41:22.283+01:00'
id: 8d14531a-1802-42de-a6b3-f88d11bac171
status: draft
type: txt
updated: '2027-01-01T07:00:08.121+01:00'
version: 1.0.0
---

# Rezept make-manifest

Zweck: tools/standard-manifest.json bauen - den sha256 jeder in
tools/standard-files.txt gelisteten Standard-Datei (feat-1, REQ-006; der Marker). Das Tool
druckt den sha256 des Manifests, der als STANDARD_MANIFEST_SHA256 in tools/standard.env
geht. Es ist ein Bauschritt, kein Gate.

## Command

```text
just make-manifest
just make-manifest --write
just make-manifest --version 1.1.0 --write
```

## Parameters

`*args`, weitergereicht an tools/release/make-manifest.py: `--version V` (die zu
dokumentierende Standard-Version; Default 0.0.0, die pre-release) und `--write` (schreibe
tools/standard-manifest.json, statt es auf stdout zu drucken).

## Exit codes

- 0: das Manifest wird erzeugt (und sein sha256 gedruckt).
- 1: das Manifest kann nicht gebaut werden - tools/standard-files.txt fehlt (der eigene
  Fehlerpfad des Skripts).
- 2: ungültige Argumente (argparse).

## Findings and fix

Kein Gate - es hat keine Befunde; seine Ausgabe ist das Manifest und sein sha256. Die
Regenerierung reitet mit dem phasenabschliessenden Commit, der eine manifest-abgedeckte
Datei berührt (die justfile, tools/gates/*.py und tools/release/*.py sind durch die Liste
abgedeckt), damit jeder Phasen-Übergang check-standard grün hält; die dokumentierte
standard_version bleibt 0.0.0, bis das release-prepare-Rezept die Release-Version schreibt
(kosmetisch - check-standard liest dieses Feld nie).

## CI job mapping

Kein CI-Job - Eigentümer-Lauf/lokaler Bauschritt; das release-prepare-Rezept wiederholt
die Regenerierung auf dem Release-Branch.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- SOP acf6bf2c-3863-4884-b951-fc65b509c10d: Adopting the CI Gate Standard

## Aktualisierungen

<!-- Neuester Eintrag zuerst -- neue Einträge direkt unter diesem Kommentar einfügen. -->

### 2026-12-27 19:31:00.000+00:00 - Erstellt

Das Rezept-TXT des `make-manifest`-Rezept (feat-4, REQ-002): Zweck, Befehl, Parameter, Exit-Codes, Befund-Interpretation und Fix, CI-Job-Zuordnung.
