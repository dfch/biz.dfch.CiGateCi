---
classification: null
created: '2027-01-01T06:59:20.466+01:00'
id: 3c45c0d3-a768-41a1-a46d-bb0f057379cc
status: draft
type: txt
updated: '2027-01-01T06:59:20.466+01:00'
version: 1.0.0
---

# Rezept release-publish

Zweck: Schritt 2 von 2 eines Standard-Releases, ausgeführt auf `main`, nachdem der
`release/*`-Pull-Request gemergt ist - verifizieren, dass `main` clean und auf origin/main
ist, dass tools/standard.env die Version dokumentiert und dass check-standard besteht, dann
vX taggen, den Tag pushen und das GitHub-Release mit dem Manifest als Asset erstellen
(gh release create --verify-tag). Tags kommen nur von `main`: das Rezept verweigert den
Lauf auf jedem anderen Branch. Eigentümer-Lauf und netzwerkabhängig (git push, gh); kein
Gate.

## Command

```text
just release-publish 1.2.1
```

## Parameters

`version` - das verpflichtende positionale Argument: die zu veröffentlichende
Standard-Version (der Tag und der Release-Titel sind `v<version>`); sie muss
STANDARD_VERSION in tools/standard.env entsprechen, das `just release-prepare <version>`
auf dem Release-Branch geschrieben hat.

## Exit codes

- 0: die Version ist veröffentlicht (Tag auf `main`, Tag gepusht, GitHub-Release mit dem
  Manifest-Asset).
- 1: eine Vorbedingung ist nicht erfüllt - der aktuelle Branch ist nicht `main`, der
  Arbeitsbaum ist nicht clean, `main` ist nicht auf origin/main, tools/standard.env
  dokumentiert eine andere Version, oder der Tag `v<version>` existiert bereits (lokal
  oder auf origin).
- Sonst ungleich 0: das Rezept stoppt beim ersten scheiternden Schritt (set -euo pipefail) -
  ein scheiterndes check-standard, der Tag-Push oder gh (Authentifizierung, Netzwerk, ein
  bestehendes Release); der scheiternde Schritt nennt sich selbst in der Ausgabe.

## Findings and fix

Kein Gate - ein scheiternder Schritt ist ein Betriebsfehler, kein Befund: das genannte
Problem beheben und erneut ausführen. Eine abweichende STANDARD_VERSION bedeutet, dass der
Release-Commit auf `main` fehlt: `just release-prepare <version>` auf dem Release-Branch
ausführen und zuerst dessen Pull Request mergen. Wurde der Tag gepusht, gh ist aber
gescheitert, das Release für den bestehenden Tag von Hand erstellen
(`gh release create v<version> tools/standard-manifest.json --verify-tag`). Nach dem Lauf
`main` zurück nach `dev` mergen.

## CI job mapping

Kein CI-Job - Eigentümer-Lauf/lokaler Releaseschritt. Die CI läuft bei Pull Requests und
Pushes auf geschützte Branches; sie erstellt nie den Tag oder das Release.

## Related documents

- TXT 3d71192e-ee2c-413d-85d9-82e752af4df9: Recipe release-prepare
- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- SOP acf6bf2c-3863-4884-b951-fc65b509c10d: Adopting the CI Gate Standard

## Aktualisierungen

<!-- Neuester Eintrag zuerst -- neue Einträge direkt unter diesem Kommentar einfügen. -->

### 2027-01-01 05:50:00.000+00:00 - Erstellt

Das Rezept-TXT des `release-publish`-Rezepts: der Eigentümer hat entschieden, dass Tags
nur von `main` kommen, deshalb ist das bisherige `release`-Rezept in release-prepare (der
Release-Branch) und release-publish (`main`) aufgeteilt.
