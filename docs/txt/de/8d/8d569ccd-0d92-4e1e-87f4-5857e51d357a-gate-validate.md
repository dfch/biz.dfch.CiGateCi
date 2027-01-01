---
classification: null
created: '2026-12-27T20:40:54.738+01:00'
id: 8d569ccd-0d92-4e1e-87f4-5857e51d357a
status: draft
type: txt
updated: '2026-12-28T06:45:57.038+01:00'
version: 1.0.0
---

# Gate validate

Zweck: jedes getrackte specmgr-Dokument des Repositorys ist gültig. Das Gate lintet die
getrackten Markdown-Dateien unter `docs/` und `.specmgr/` mit `specmgr lint` der gepinnten
SPECMGR_VERSION (tools/versions.env): ein Schema-Verstoss, ein fehlerhafter
`## Updates`-Eintrag oder ein nicht parsebarer Body lässt das Dokument, das ihn trägt, fehlschlagen.
Nicht getrackte und git-ignorierte Dateien werden nicht geprüft, und Markdown-Dateien, die
keine specmgr-Dokumente sind, zählen als übersprungen. Ein Lauf, der kein Dokument findet,
schlägt fehl: ein Gate, das nichts prüft, schützt nichts.

## Command

```text
just validate
```

Das Rezept startet das Gate-Skript `tools/gates/validate.py` mit `uv run --frozen python`.

## Parameters

Keine. Das Rezept nimmt keine Argumente an, und das Skript lehnt jedes ab.

## Exit codes

- 0: jedes getrackte Dokument besteht `specmgr lint`.
- 1: mindestens ein Dokument hat einen Parse- oder Schema-Fehler; der Report nennt die
  Datei und den Fehler.
- 2: das Gate kann nicht entscheiden - ein Bedienungsfehler oder kein getracktes
  specmgr-Dokument gefunden.

## Findings and fix

Ein Befund ist der Lint-Fehler eines Dokuments: das Dokument beheben (den gemeldeten
Schema-Verstoss, einen fehlerhaften Updates-Eintrag, einen nicht parsebaren Abschnitt) und
`just validate` erneut ausführen. Der Regelsatz ist die gepinnte specmgr-Version; ein
Dokument, das erst nach einem Versions-Bump fehlschlägt, ist eine Versionsangleichung für
den Eigentümer, keine Dokumentbearbeitung.

## CI job mapping

Der CI-Job `validate` (.github/workflows/ci.yml) führt `just validate` nach der
Setup-Action aus; die Job-ID ist der Rezeptname. Der Job gehört zur verpflichtenden Gate-Menge.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Aktualisierungen

<!-- Neuester Eintrag zuerst -- neue Einträge direkt unter diesem Kommentar einfügen. -->

### 2026-12-27 19:31:00.000+00:00 - Erstellt

Das Rezept-TXT des `validate`-Gates (feat-4, REQ-002): Zweck, Befehl, Parameter, Exit-Codes, Befund-Interpretation und Fix, CI-Job-Zuordnung.
