---
classification: null
created: '2026-12-27T20:40:54.867+01:00'
id: 7a2f8b1d-e22b-4a37-bb31-874d4ecb3157
status: draft
type: txt
updated: '2026-12-28T06:45:56.935+01:00'
version: 1.0.0
---

# Gate check-pins

Zweck: jeder Pin ist exakt und gleich tools/versions.env, der einzigen Quelle der Wahrheit
für die Tool-Versionen (feat-1, REQ-003/REQ-004). Die Gate-Skripte lesen versions.env;
dieses Gate vergleicht die Dateien, die es nicht lesen können. Es meldet einen Befund für
einen fehlenden erforderlichen Schlüssel, eine ungenaue `*_VERSION` oder ein fehlerhaftes
`*_IMAGE` in versions.env; eine `.python-version` oder ein `minimum_pre_commit_version`,
der vom Pin abweicht; ein Workflow- oder Action-`uses:`, das keine lokale Action ist, kein
digest-gepinnter Container ist oder kein Pin mit vollständigem Commit-SHA und
Versionskommentar ist; einen Setup-Action-Input ohne seinen Versions-Input oder mit
falscher Version; einen lokalen Action-Input, dessen Default nicht der gepinnte Wert ist;
einen `tool==version`-Text-Pin mit einer anderen Version; ein Container-Image in tools/
oder der justfile ohne `@sha256:`.

## Command

```text
just check-pins
```

Das Rezept startet das Gate-Skript `tools/gates/check_pins.py` mit `uv run --frozen python`.

## Parameters

Über das Rezept keine. Das Skript akzeptiert `--root DIR` (die Fixture-Tests nutzen es).

## Exit codes

- 0: jeder Pin ist exakt und gleich tools/versions.env.
- 1: mindestens ein Pin weicht ab, fehlt oder ist ungenau; jeder Befund nennt die Datei,
  die Zeile, den erwarteten und den tatsächlichen Wert.
- 2: das Gate kann nicht entscheiden - tools/versions.env fehlt oder ist unlesbar oder
  eine geprüfte Datei kann nicht gelesen werden.

## Findings and fix

Den wiederholten Pin so beheben, dass er tools/versions.env gleich ist - und wenn sich die
Version selbst ändert, versions.env und jede Stelle, die check-pins vergleicht, im
derselben Commit ändern - dann `just check-pins` erneut ausführen. Eine ungenaue Version
(1.2 statt 1.2.3) oder eine Container-Referenz ohne Digest ist ein Pinning-Verstoss, auch
wenn die Version stimmt.

## CI job mapping

Der CI-Job `check-pins` führt `just check-pins` aus; die Job-ID ist der Rezeptname. Der Job
gehört zur verpflichtenden Gate-Menge.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Aktualisierungen

<!-- Neuester Eintrag zuerst -- neue Einträge direkt unter diesem Kommentar einfügen. -->

### 2026-12-27 19:31:00.000+00:00 - Erstellt

Das Rezept-TXT des `check-pins`-Gates (feat-4, REQ-002): Zweck, Befehl, Parameter, Exit-Codes, Befund-Interpretation und Fix, CI-Job-Zuordnung.
