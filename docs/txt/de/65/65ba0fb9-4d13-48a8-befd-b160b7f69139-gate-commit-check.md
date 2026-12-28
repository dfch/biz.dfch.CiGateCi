---
classification: null
created: '2026-12-27T20:40:54.804+01:00'
id: 65ba0fb9-4d13-48a8-befd-b160b7f69139
status: draft
type: txt
updated: '2026-12-28T06:45:56.782+01:00'
version: 1.0.0
---

# Gate commit-check

Zweck: die Commit-Meldungen eines Bereichs folgen Conventional Commits (feat-1,
REQ-005/REQ-009). Die Regel hat eine Quelle: den pygrep-Hook `conventional-commit` in
`.pre-commit-config.yaml`; das Gate liest seinen Eintrags-Regex und seine Argumente und
wendet sie an, wie pre-commit es tut (--multiline, --negate), damit Hook und Gate nicht
auseinanderdriften. Merge-Commits werden übersprungen, Commits, die bereits auf einem
geschützten Branch liegen (origin/dev, origin/main, origin/release/*), werden übersprungen,
und ein Push-Lauf schliesst jeden geschützten Ref aus, ausser dem gepushten.

## Command

```text
just commit-check
just commit-check origin/dev..HEAD
```

Das Rezept startet das Gate-Skript `tools/gates/commit_check.py` mit `uv run --frozen python`.

## Parameters

`*args`: ein optionaler Commit-Bereich (`<base>..<head>`, z. B. `origin/dev..HEAD`). Ohne
Argument kommt der Bereich aus dem GitHub-Ereignis-Payload in CI (pull_request: base..head;
push: before..after, oder nur after für einen neuen Branch), sonst `origin/dev..HEAD`.

## Exit codes

- 0: jede geprüfte Meldung entspricht dem Hook-Regex.
- 1: mindestens eine Meldung verstösst gegen Conventional Commits; der Report nennt den
  Commit.
- 2: das Gate kann nicht entscheiden - ein unbekanntes Argument, ein fehlender oder
  unlesbarer Ereignis-Payload oder ein base/head-Commit, der nicht im Klon ist (fail
  closed).

## Findings and fix

Der Befund nennt den verletzenden Commit und seine Meldung: die Meldung in die Form neu
schreiben, die der Hook-Regex definiert (git rebase oder git commit --amend für die Spitze)
und erneut ausführen. Ein Befund über den Bereich (ein unbekannter Commit) zeigt auf die
Checkout-Tiefe: der CI-Job checkt mit fetch-depth 0 aus.

## CI job mapping

Der CI-Job `commit-check` führt `just commit-check` mit fetch-depth 0 und
persist-credentials false aus; die Job-ID ist der Rezeptname. Der Job gehört zur
verpflichtenden Gate-Menge.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard

## Aktualisierungen

<!-- Neuester Eintrag zuerst -- neue Einträge direkt unter diesem Kommentar einfügen. -->

### 2026-12-27 19:31:00.000+00:00 - Erstellt

Das Rezept-TXT des `commit-check`-Gates (feat-4, REQ-002): Zweck, Befehl, Parameter, Exit-Codes, Befund-Interpretation und Fix, CI-Job-Zuordnung.
