---
classification: null
created: '2026-12-27T20:41:22.379+01:00'
id: 3d71192e-ee2c-413d-85d9-82e752af4df9
status: draft
type: txt
updated: '2026-12-27T20:41:22.379+01:00'
version: 1.0.0
---

# Rezept release

Zweck: eine Standard-Version veröffentlichen - das Manifest mit der dokumentierten Version
regenerieren (`--version` und `--write`), seinen sha256 in tools/standard.env pinnen,
check-standard ausführen, die zwei Marker-Dateien committen (chore(release): vX), vX taggen
und das GitHub-Release mit dem Manifest als Asset erstellen (gh release create).
Eigentümer-Lauf und netzwerkabhängig (gh); kein Gate.

## Command

```text
just release 1.1.0
```

## Parameters

`version` - das verpflichtende positionale Argument: die zu veröffentlichende
Standard-Version (der Tag und der Release-Titel sind `v<version>`).

## Exit codes

- 0: die Version ist veröffentlicht (Manifest, Pin, Commit, Tag, Release-Asset).
- Ungleich 0: das Rezept stoppt beim ersten scheiternden Schritt (set -euo pipefail) - ein
  scheiterndes check-standard, eine fehlende git- oder gh-Voraussetzung oder ein Tag oder
  Release, das bereits existiert; der scheiternde Schritt nennt sich selbst in der Ausgabe.

## Findings and fix

Kein Gate - ein scheiternder Schritt ist ein Betriebsfehler, kein Befund: das genannte
Problem beheben (den Pin, den Commit, die gh-Authentifizierung oder das Netzwerk) und
erneut ausführen; jeder Schritt regeneriert sein Artefakt, bevor er es schreibt. Vor dem
Lauf: das Manifest prüfen (`just make-manifest` druckt es ohne zu schreiben) und den
Arbeitsbaum so clean haben, dass die zwei Marker-Dateien committet werden können.

## CI job mapping

Kein CI-Job - Eigentümer-Lauf/lokaler Releaseschritt. Die CI läuft bei Pull Requests und
Pushes auf geschützte Branches; sie erstellt nie den Tag oder das Release.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- SOP acf6bf2c-3863-4884-b951-fc65b509c10d: Adopting the CI Gate Standard

## Aktualisierungen

<!-- Neuester Eintrag zuerst -- neue Einträge direkt unter diesem Kommentar einfügen. -->

### 2026-12-27 19:31:00.000+00:00 - Erstellt

Das Rezept-TXT des `release`-Rezept (feat-4, REQ-002): Zweck, Befehl, Parameter, Exit-Codes, Befund-Interpretation und Fix, CI-Job-Zuordnung.
