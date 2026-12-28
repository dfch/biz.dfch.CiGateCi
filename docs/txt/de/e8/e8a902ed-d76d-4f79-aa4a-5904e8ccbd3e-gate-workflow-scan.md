---
classification: null
created: '2026-12-27T20:41:06.611+01:00'
id: e8a902ed-d76d-4f79-aa4a-5904e8ccbd3e
status: draft
type: txt
updated: '2026-12-28T06:45:57.184+01:00'
version: 1.0.0
---

# Gate workflow-scan

Zweck: die Workflows, die lokalen Actions und die Dependabot-Konfiguration haben keine
Sicherheitsbefunde von zizmor (feat-1, REQ-005) - Template-Injection, zu breite
Berechtigungen, nach dem Checkout behaltene Zugangsdaten und in .github/dependabot.yml ein
fehlender Cooldown. zizmor von ZIZMOR_VERSION (tools/versions.env) läuft mit uvx, offline
- nur die Audits, die keine GitHub-API brauchen - und wird von .github/zizmor.yml
konfiguriert (mit --config übergeben, damit er auch für Pfade ausserhalb von .github/ gilt).

## Command

```text
just workflow-scan
```

Das Rezept startet das Gate-Skript `tools/gates/workflow_scan.py` mit `uv run --frozen python`.

## Parameters

Über das Rezept keine. Mit Pfaden durchsucht das Skript die angegebenen Pfade statt des
.github/-Baums des Repositorys (die Tests nutzen das).

## Exit codes

- 0: kein zizmor-Befund. Ein Repository ohne Workflows und lokale Actions besteht mit der
  Meldung "no workflows" - der Fixture-Pfad, kein Überspringen dieses Repositorys.
- 1: mindestens ein zizmor-Befund; der Report nennt die Audit-id, die Datei und die Zeile.
- 2: das Gate kann nicht entscheiden - das gepinnte zizmor kann nicht laufen oder ein Pfad
  kann nicht gelesen werden.

## Findings and fix

Jeder Befund trägt die zizmor-Audit-id und ihren Remediation-Hinweis: ihn in dem
genannten Workflow, der lokalen Action oder der Dependabot-Datei anwenden. Den Scan offline
halten: ein Audit, das die GitHub-API braucht, ist hier nicht konfiguriert, und ein Befund
wird nie durch Entfernen der Konfiguration zum Schweigen gebracht.

## CI job mapping

Der CI-Job `workflow-scan` führt `just workflow-scan` aus; die Job-ID ist der Rezeptname.
Der Job gehört zur verpflichtenden Gate-Menge.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Aktualisierungen

<!-- Neuester Eintrag zuerst -- neue Einträge direkt unter diesem Kommentar einfügen. -->

### 2026-12-27 19:31:00.000+00:00 - Erstellt

Das Rezept-TXT des `workflow-scan`-Gates (feat-4, REQ-002): Zweck, Befehl, Parameter, Exit-Codes, Befund-Interpretation und Fix, CI-Job-Zuordnung.
