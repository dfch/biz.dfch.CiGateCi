---
classification: null
created: '2026-12-27T20:41:22.379+01:00'
id: 3d71192e-ee2c-413d-85d9-82e752af4df9
status: draft
type: txt
updated: '2027-01-01T07:02:06.144+01:00'
version: 1.0.0
---

# Rezept release-prepare

Zweck: Schritt 1 von 2 eines Standard-Releases, ausgeführt auf einem `release/*`-Branch -
das Manifest mit der dokumentierten Version regenerieren (`--version` und `--write`),
seinen sha256 in tools/standard.env pinnen, check-standard ausführen und die zwei
Marker-Dateien committen (chore(release): vX). Es erstellt keinen Tag und kein
GitHub-Release: Tags kommen nur von `main`, deshalb läuft Schritt 2
(`just release-publish`) auf `main`, nachdem der Release-Branch gemergt ist.
Eigentümer-Lauf; kein Gate.

## Command

```text
just release-prepare 1.2.1
```

## Parameters

`version` - das verpflichtende positionale Argument: die vorzubereitende Standard-Version
(der Commit-Betreff ist `chore(release): v<version>`; der Tag `v<version>` folgt in
Schritt 2).

## Exit codes

- 0: der Release-Commit liegt auf dem Release-Branch (Manifest und Pin).
- 1: eine Vorbedingung ist nicht erfüllt - der aktuelle Branch ist nicht `release/*`, der
  Arbeitsbaum ist nicht clean, der Tag `v<version>` existiert bereits (lokal oder auf
  origin), oder tools/standard.env dokumentiert die Version bereits (das Release ist
  vorbereitet - kein zweiter Release-Commit).
- Sonst ungleich 0: das Rezept stoppt beim ersten scheiternden Schritt (set -euo pipefail) -
  ein scheiterndes check-standard oder ein scheiternder git-Schritt; der scheiternde
  Schritt nennt sich selbst in der Ausgabe.

## Findings and fix

Kein Gate - ein scheiternder Schritt ist ein Betriebsfehler, kein Befund: das genannte
Problem beheben und erneut ausführen. Vor dem Lauf: das Manifest prüfen
(`just make-manifest` druckt es ohne zu schreiben) und alles andere committen. Der
Release-Ablauf: `release/x.y` von `dev` abzweigen, dieses Rezept ausführen, den Branch
pushen, den Pull Request nach `main` öffnen (check-branch-flow verlangt den
`release/*`-Head), ihn mit einem Merge-Commit mergen, `just release-publish <version>` auf
`main` ausführen, dann `main` zurück nach `dev` mergen.

## CI job mapping

Kein CI-Job - Eigentümer-Lauf/lokaler Releaseschritt. Der Pull Request nach `main` führt
die volle CI auf dem Release-Commit aus; check-standard besteht nur mit dem regenerierten
Manifest.

## Related documents

- TXT 3c45c0d3-a768-41a1-a46d-bb0f057379cc: Recipe release-publish
- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- SOP acf6bf2c-3863-4884-b951-fc65b509c10d: Adopting the CI Gate Standard

## Aktualisierungen

<!-- Neuester Eintrag zuerst -- neue Einträge direkt unter diesem Kommentar einfügen. -->

### 2027-01-01 05:50:00.000+00:00 - In release-prepare und release-publish aufgeteilt

Der Eigentümer hat entschieden, dass Tags nur von `main` kommen: das bisherige
`release`-Rezept ist aufgeteilt. Dieses Rezept behält das Manifest, den Pin und den
Release-Commit auf dem `release/*`-Branch; `release-publish` taggt und veröffentlicht nach
dem Merge von `main` aus.

### 2026-12-27 19:31:00.000+00:00 - Erstellt

Das Rezept-TXT des `release`-Rezept (feat-4, REQ-002): Zweck, Befehl, Parameter, Exit-Codes, Befund-Interpretation und Fix, CI-Job-Zuordnung.
