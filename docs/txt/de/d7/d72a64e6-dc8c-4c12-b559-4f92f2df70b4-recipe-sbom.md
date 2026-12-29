---
classification: null
created: '2026-12-29T09:31:18.318+01:00'
id: d72a64e6-dc8c-4c12-b559-4f92f2df70b4
status: draft
type: txt
updated: '2026-12-29T09:31:18.318+01:00'
version: 1.0.0
---

# Recipe sbom

Zweck: der SBOM-Builder des Supply-Chain-Trios (feat-6-gate-improvement-1-2-0, task
120.100; REQ-002): er erstellt die CycloneDX-SBOM-Dateien des Repositorys in build/sbom/
(die SpecMgrDemo-Ausgabekonvention build/sbom/*.cdx.json). Ein SBOM pro Sprachpaket, das
das Repository trägt; die Erkennung liest die Manifeste an der Wurzel (das SpecMgrDemo-
Modell): python (pyproject.toml oder uv.lock) und js-ts (package.json) über cdxgen (das
npm-Paket @cyclonedx/cdxgen, die gepinnte CDXGEN_VERSION, in build/tools/cdxgen mit npm
installiert, Lizenz-Compliance-Profil, die venv-Selektoren entfernt); java (pom.xml) über
das Maven-Wrapper mit dem gepinnten cyclonedx-maven-plugin (CYCLONEDX_MAVEN_PLUGIN_VERSION;
der Wrapper pinnt Maven, das Maven der Maschine wird nie verwendet). Ein Repository ohne
Manifest bekommt ein gültiges SBOM mit `components: []` (project.cdx.json, die
SpecMgrDemo-Konvention). Das Skript löscht zuerst die alten *.cdx.json-Dateien, damit keine
alte Datei für die neue durchgehen kann. Dies ist ein Builder, kein Gate: die vuln-scan-
und license-check-Gates lesen die Dateien (sbom ist ihre Voraussetzung in der justfile; es
hat keinen eigenen CI-Job).

## Command

```text
just sbom
```

Das Rezept startet das Builder-Skript `tools/gates/sbom.py` mit `uv run --frozen python`.

## Parameters

Über das Rezept keine. Das Skript akzeptiert `--root DIR` (die Tests verwenden
Fixture-Bäume).

## Exit codes

- 0: die SBOM-Dateien sind erstellt (eine pro erkanntem Paket oder das leere SBOM).
- 1: wird nicht verwendet - der Builder hat keinen Befund-Zustand; ein fehlgeschlagener
  Lauf ist ein operationeller Fehler.
- 2: ein operationeller Fehler - ein Manifest ohne sein Tool oder seinen Pin (cdxgen, die
  npm-Installation, CYCLONEDX_MAVEN_PLUGIN_VERSION) oder ein fehlgeschlagener Lauf.

## Findings and fix

Der Builder hat keine Befunde; ein Stopp nennt das fehlende Tool oder den Pin. Der Fix: Das
Tool des Pakets einbinden (die Paket-READMEs dokumentieren die Installationspfade -
packs/java für das cyclonedx-maven-plugin, packs/js-ts und packs/python für cdxgen) und
erneut ausführen. Für den ersten cdxgen-Lauf ist das Netzwerk nötig (das
Lizenz-Compliance-Profil fragt die Registries ab).

## CI job mapping

Kein eigener CI-Job - der Builder der vuln-scan- und license-check-Gates (die beiden Gates
haben sbom als Voraussetzung in der justfile; ihre CI-Jobs führen ihn mit ihnen aus).

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Aktualisierungen

<!-- Neuester Eintrag zuerst -- neue Einträge direkt unter diesem Kommentar einfügen. -->

### 2026-12-29 08:29:54.927+00:00 - Erstellt

Das Rezept-TXT des `sbom`-Builders (feat-6, REQ-002): Zweck, Befehl, Parameter, Exit-Codes, Befund-Interpretation und Fix, CI-Job-Zuordnung.
