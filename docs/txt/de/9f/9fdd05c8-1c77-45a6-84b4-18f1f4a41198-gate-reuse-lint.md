---
classification: null
created: '2026-12-27T20:41:06.710+01:00'
id: 9fdd05c8-1c77-45a6-84b4-18f1f4a41198
status: draft
type: txt
updated: '2026-12-29T21:28:31.933+01:00'
version: 1.0.0
---

# Gate reuse-lint

Zweck: das Repository erfüllt die REUSE-Spezifikation 3.3 (feat-1, REQ-005): jede Datei hat
ihr Urheberrecht und ihre Lizenz (MIT), in einem Kopfkommentar oder in einer Annotation von
REUSE.toml, und jede Lizenz hat ihren Text in LICENSES/. Das Tool ist reuse von
REUSE_VERSION (tools/versions.env) mit uvx und dem charset-normalizer-Extra, daher wird
keine libmagic benötigt. reuse überspringt die Dateien, die .gitignore ignoriert, und listet
die Dateien nicht getrackter Ordner, daher prüft ein lokaler Lauf auch neue Dateien vor
ihrem Commit (und kann Build-Ausgabe innerhalb eines neuen, nicht getrackten Ordners melden;
sie ist weg, sobald der Ordner getrackt ist).

Der Annotationsbereich bleibt bei den Dateien, die keinen Kopf tragen können (feat-6,
REQ-009): reuse lint bleibt die Per-Datei-Lizenzprüfung, und die SPDX-Liste (`reuse spdx`)
bleibt ein Release-Artefakt - kein Gate-Eingang. Die packs/**-Annotation schrumpft auf die
Paket-READMEs, wenn ein Paket eine Datei trägt, die ihren eigenen SPDX-Header trägt: die
Datei behält ihren eigenen SPDX-Header (die breitere Bedingung der Entscheidung D28, in
D34 ausdrücklich festgehalten - das wörtliche "Gateskript" aus REQ-009 wird als diese
Bedingung gelesen). Die Bedingung gilt, seit packs/python die dead-code-Whitelist
packs/python/deadcode-whitelist/whitelist.py trägt, die ihren eigenen Header trägt; die
Annotation deckt packs/*/README.md ab.

## Command

```text
just reuse-lint
```

Das Rezept startet das Gate-Skript `tools/gates/reuse_lint.py` mit `uv run --frozen python`.

## Parameters

Keine. Das Rezept nimmt keine Argumente an, und das Skript lehnt jedes ab.

## Exit codes

- 0: jede Datei ist SPDX-konform.
- 1: mindestens einer Datei fehlt ihr Urheberrecht oder ihre Lizenz oder sie ist falsch
  formatiert; reuse nennt die Datei und das Problem.
- 2: das Gate kann nicht entscheiden - das gepinnte reuse kann nicht laufen.

## Findings and fix

Den SPDX-Kopf (Urheberrecht und Lizenz) der genannten Datei hinzufügen oder sie in
REUSE.toml annotieren, wenn die Datei keinen Kopf tragen kann (eine generierte Datei - das
Muster der generierten README-Varianten), und LICENSES/MIT.txt behalten. `just reuse-lint`
erneut ausführen, bis er besteht.

## CI job mapping

Der CI-Job `reuse-lint` führt `just reuse-lint` aus; die Job-ID ist der Rezeptname. Der Job
gehört zur verpflichtenden Gate-Menge.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Aktualisierungen

<!-- Neuester Eintrag zuerst -- neue Einträge direkt unter diesem Kommentar einfügen. -->

### 2026-12-29 11:27:12.469+00:00 - Die Verkürzungsbedingung, wie sie ist

Die Dokumentation nannte die Verkürzungsbedingung von packs/** "wenn ein Paket ein
Gateskript trägt" und begründete sie mit whitelist.py - das kein Gateskript ist (feat-6-
Dokumentations-Fix-Runde, Befund E1). Die Formulierung stimmt mit der breiteren Bedingung
überein, die der Plan aufzeichnet (die Entscheidungen D28, D34: eine pack-eigene Datei mit
ihrem eigenen SPDX-Header; das wörtliche "Gateskript" aus REQ-009 wird als diese
Bedingung gelesen). REUSE.toml trägt dieselbe Formulierung.

### 2026-12-29 08:34:00.000+00:00 - Die REUSE-Annotationsbereichsregel

Die Schrumpfungsregel packs/** von REQ-009 aufgezeichnet: die Annotation schrumpft auf die
Paket-READMEs, wenn ein Paket ein Gateskript trägt und das Skript einen eigenen SPDX-Header
bekommt; reuse lint bleibt die Per-Datei-Lizenzprüfung und die SPDX-Liste (reuse spdx) bleibt
ein Release-Artefakt (feat-6, task 170.120).

### 2026-12-27 19:31:00.000+00:00 - Erstellt

Das Rezept-TXT des `reuse-lint`-Gates (feat-4, REQ-002): Zweck, Befehl, Parameter, Exit-Codes, Befund-Interpretation und Fix, CI-Job-Zuordnung.
