---
classification: null
created: '2026-12-27T20:41:06.554+01:00'
id: 122b6622-e21e-43a9-ac42-2814912da75a
status: draft
type: txt
updated: '2026-12-28T06:45:56.625+01:00'
version: 1.0.0
---

# Gate check-workflows

Zweck: die Workflows sind korrekt und jeder Job führt ein Gate aus (feat-1,
REQ-001/REQ-005). Zwei Prüfungen, beide müssen bestehen: die Form jedes Workflows
(permissions exakt `contents: read`; jeder Job hat Schritte und genau einen `run:`-Schritt,
der exakt `just <job id>` ist, wobei die Job-ID ein Rezept der justfile ist; ein Job-`name:`
gleich seiner id; ein Run-Schritt trägt nur name/run/env und kein Schritt hat `shell:`; ein
pull_request_target-Workflow checkt nie den Kopf des Pull Requests und jeder Checkout setzt
persist-credentials false), und actionlint mit shellcheck im gepinnten
ACTIONLINT_IMAGE-Container von tools/versions.env, ohne Netzwerk, mit dem Repository schreibgeschützt
eingebunden.

## Command

```text
just check-workflows
```

Das Rezept startet das Gate-Skript `tools/gates/check_workflows.py` mit `uv run --frozen python`.

## Parameters

Über das Rezept keine. Das Skript akzeptiert optional Workflow-Dateien und
`--justfile FILE` (die Fixture-Tests nutzen sie; angegebene Dateien müssen innerhalb des
Repositorys liegen, sie werden in den Container eingebunden).

## Exit codes

- 0: die Form-Prüfungen und actionlint bestehen. Ein Repository ohne Workflow-Dateien
  besteht mit der Meldung "no workflows" - der Fixture-Pfad, kein Überspringen dieses
  Repositorys.
- 1: mindestens ein Form-Verstoss oder actionlint-Befund; der Report nennt den Job, die
  Datei und die Zeile.
- 2: das Gate kann nicht entscheiden - ein Workflow kann nicht geparst werden, oder der
  gepinnte Container oder das Tool fehlt.

## Findings and fix

Ein Form-Befund: das Workflow-YAML auf den Vertrag bringen - ein Rezept pro Job, die
Sicherheits-Baseline aus Step 6 der SOP. Ein actionlint-Befund: den Workflow oder die
lokale Action beheben, die er nennt. Kein Gate Netzwerkzugriff hinzufügen und keine
Gate-Logik in YAML verlagern.

## CI job mapping

Der CI-Job `check-workflows` führt `just check-workflows` aus; die Job-ID ist der
Rezeptname. Der Job gehört zur verpflichtenden Gate-Menge.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Aktualisierungen

<!-- Neuester Eintrag zuerst -- neue Einträge direkt unter diesem Kommentar einfügen. -->

### 2026-12-27 19:31:00.000+00:00 - Erstellt

Das Rezept-TXT des `check-workflows`-Gates (feat-4, REQ-002): Zweck, Befehl, Parameter, Exit-Codes, Befund-Interpretation und Fix, CI-Job-Zuordnung.
