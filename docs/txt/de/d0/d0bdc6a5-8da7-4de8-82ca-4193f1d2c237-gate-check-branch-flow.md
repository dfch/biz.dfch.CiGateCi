---
classification: null
created: '2026-12-29T09:31:29.293+01:00'
id: d0bdc6a5-8da7-4de8-82ca-4193f1d2c237
status: draft
type: txt
updated: '2026-12-29T09:31:29.293+01:00'
version: 1.0.0
---

# Gate check-branch-flow

Zweck: ein Pull-Request nach `main` kommt von einem `release/*`-Branch dieses
Repositorys (feat-6-gate-improvement-1-2-0, task 140.110; REQ-006; das GraphMgr-Präzedenz).
Das Branch-Modell: Feature-Branches werden in `dev` gemerged; ein Release-Branch
`release/x.y` wird von `dev` erzeugt und in `main` gemerged; `main` empfängt nur
Merges von `release/*` dieses Repositorys. Die Rulesets können den Head-Branch eines Pull-
Requests nicht einschränken, also tut es das Gate als required check. Bei einem Pull-Request-
Event vertraut das Gate dem gespeicherten Event-Payload nicht: es nimmt nur die Pull-Request-
Nummer und das Repository aus dem Payload ($GITHUB_EVENT_PATH) und liest den AKTUELLEN
Zustand des Pull-Requests aus der REST-API (`GET /repos/{owner}/{repo}/pulls/{number}`, mit
$GITHUB_TOKEN unter $GITHUB_API_URL), damit ein erneuter Lauf eines alten Jobs die Basis von
heute prüft, nicht die des Events. Wenn die Basis-Ref `main` ist, muss die Head-Ref mit
`release/` beginnen (und einen Namen danach haben), und das Head-Repository muss das
Basis-Repository sein (ein Fork-Branch mit dem Namen `release/x` scheitert, und ein Head
ohne Repository - ein gelöschter Fork - ebenfalls). Pull-Requests nach `dev`, `release/*`
oder einen anderen Branch sind nicht eingeschränkt. Für den Aktivitätstyp `edited` mit
geänderter Basis ist `changes.base.ref.from` die alte Basis und wird nur ausgegeben.

## Command

```text
just check-branch-flow
just check-branch-flow --base REF --head REF
```

Das Rezept startet das Gate-Skript `tools/gates/check_branch_flow.py` mit `uv run --frozen
python`.

## Parameters

`*args`, an das Skript weitergegeben: `--base REF --head REF` simuliert einen Pull-
Request lokal, ohne die API und ohne einen Token (beide werden verlangt; sie haben Vorrang
vor dem Event); `--base-repo OWNER/NAME` und `--head-repo OWNER/NAME` vergleichen die
Repositories wie bei einem Event (ohne sie ist der simulierte Head im Basis-Repository).

## Exit codes

Der Haus-Vertrag 0/1/2, fail closed.

- 0: bestanden - der Pull-Request folgt dem Branch-Modell, oder es gibt keinen Pull-Request
  zu prüfen (ein Push-Event, jedes andere Event, ein lokaler Lauf ohne Event).
- 1: ein Befund - der Pull-Request folgt nicht dem Branch-Modell (ein Non-Release-Head nach
  `main`, ein Fork-Head, ein Head ohne Repository).
- 2: das Gate kann nicht entscheiden (fail closed) - ein Pull-Request- oder Push-Event,
  dessen Payload fehlt oder unlesbar ist, ein Pull-Request-Event ohne Nummer oder
  Repository, kein $GITHUB_TOKEN, ein Netzwerkfehler, eine Antwort ungleich HTTP 200, eine
  Antwort ohne die Refs; oder ein Benutzungsfehler.

## Findings and fix

Der Befund nennt die Head- und Basis-Refs des aktuellen Zustands. Ein Non-Release-Pull-
Request nach `main`: ihn von einem `release/*`-Branch dieses Repositorys öffnen (das
Branch-Modell) oder auf einen anderen Branch zielen lassen. Die fail-closed-Modi sind
operationell: der CI-Job liefert den Event-Kontext und den Token (pull_request_target mit
pull-requests:read); ein lokaler Lauf besteht ohne Event.

## CI job mapping

Der CI-Job `check-branch-flow` läuft im Workflow branch-flow.yml (pull_request_target mit
den Aktivitätstypen opened, reopened, synchronize und edited; die Job-Berechtigungen
contents:read plus pull-requests:read; das 15-Minuten-Timeout) - NICHT in ci.yml: ein
pull_request_target-Trigger dort würde alle ci.yml-Jobs ausführen, also hält das
GraphMgr-Präzedenz den Trigger auf diesen günstigen Job beschränkt. Die Job-ID ist der
Rezeptname.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Aktualisierungen

<!-- Neuester Eintrag zuerst -- neue Einträge direkt unter diesem Kommentar einfügen. -->

### 2026-12-29 08:29:54.927+00:00 - Erstellt

Das Rezept-TXT des `check-branch-flow`-Gates (feat-6, REQ-006): Zweck, Befehl, Parameter, Exit-Codes, Befund-Interpretation und Fix, CI-Job-Zuordnung.
