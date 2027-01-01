---
classification: null
created: '2026-12-29T09:31:18.459+01:00'
id: 44f867f4-6eec-4a8f-9052-1d0c203ad150
status: draft
type: txt
updated: '2026-12-31T23:53:16.996+01:00'
version: 1.0.0
---

# Gate license-check

Zweck: die Lizenzen der SBOM-Dateien gegen die Liste der erlaubten Lizenzen, mit der
NOTICE- und Lizenz-Attributions-Prüfung eingelegt (feat-6-gate-improvement-1-2-0, task
120.120; REQ-002; die SpecMgrDemo- und das SpecMgr-Modell). Das Gate ist OPTIONAL und
opt-in gemäss Entscheidung D20: der Standard bringt das Rezept, das Gate-Skript und die
Dokumentation; ein konsumierendes Repository aktiviert es in seiner eigenen justfile und
CI. Es liest die SBOM-Dateien build/sbom/*.cdx.json von `just sbom` (das Rezept hat sbom
als Voraussetzung) und vergleicht die Lizenz jeder Komponente (verschachtelte Komponenten
eingeschlossen) mit tools/license/permitted-licenses.txt (eine SPDX-Lizenz oder eine
`lizenz WITH Ausnahme`, pro Zeile) und der Namentabelle tools/license/license-names.txt
(ein freier Name => SPDX-Ausdruck; der Seed bildet die freien Namen des Bestands ab). Die
Bibliothek license-expression parst die Ausdrücke: OR ist erlaubt, wenn eine Alternative
erlaubt ist, AND, wenn alle Teile erlaubt sind, `X WITH Y` ist ein Eintrag als Ganzes. Das
Gate schlägt fehl geschlossen (fail closed): eine Komponente ohne Lizenz, ein freier Name,
den die Tabelle nicht kennt, ein LicenseRef oder DocumentRef oder ein Ausdruck, den die
Bibliothek nicht parsen kann, ist NOT KNOWN und stoppt das Gate; eine bekannte Lizenz, die
nicht in der Liste ist, ist NOT PERMITTED und stoppt das Gate ebenfalls. Die NOTICE-Prüfung
(das SpecMgr-Modell: die NOTICE listet die direkten Laufzeit-Abhängigkeiten; für die
AGPL-Familie-Repositories): wo eine NOTICE-Datei an der Wurzel existiert, muss sie jede
direkte Laufzeit-Abhängigkeit des SBOM listen (eine Top-Level-Komponente, deren Scope fehlt
oder `required` ist; die Namenszuordnung ist case-insensitiv, `-`, `_` und `.` werden
ignoriert); ein Repository ohne NOTICE-Datei überspringt die Prüfung.

## Command

```text
just license-check
```

Das Rezept startet das Gate-Skript `tools/gates/license_check.py` mit `uv run --frozen
python`, nach der `sbom`-Voraussetzung.

## Parameters

Über das Rezept keine. Das Skript akzeptiert `--root DIR` (die Tests verwenden
Fixture-Bäume).

## Exit codes

Der Haus-Vertrag 0/1/2.

- 0: alle Lizenzen erlaubt und die NOTICE-Prüfung vollständig oder übersprungen.
- 1: mindestens eine Lizenz NOT PERMITTED oder NOT KNOWN oder eine NOTICE-Lücke; das Gate
  nennt jede Komponente und ihren Status.
- 2: ein operationeller Fehler - eine Datei fehlt oder ist falsch: der SBOM-Ordner, die
  Liste der erlaubten Lizenzen, die Namentabelle.

## Findings and fix

Jede Komponente gibt OK oder STOP mit ihrem Status aus. NOT PERMITTED: die Lizenz als
Eigentümer-Entscheidung zu tools/license/permitted-licenses.txt hinzufügen oder die
Abhängigkeit ersetzen. NOT KNOWN: den freien Namen zu tools/license/license-names.txt
hinzufügen (`name => SPDX-Ausdruck`) oder die Lizenz-Metadaten an ihrer Quelle
reparieren. Eine NOTICE-Lücke: die direkte Laufzeit-Abhängigkeit zur NOTICE hinzufügen. Die
beiden Listen sind pro-Repository-Konfiguration (die Seeds bringt der Standard mit).

## CI job mapping

Der CI-Job `license-check` führt `just license-check` mit einem Timeout von 20 Minuten
aus; die Job-ID ist der Rezeptname. Das Gate ist optional per D20; die Adoption ist pro
konsumierendem Repository.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Aktualisierungen

<!-- Neuester Eintrag zuerst -- neue Einträge direkt unter diesem Kommentar einfügen. -->

### 2026-12-29 08:29:54.927+00:00 - Erstellt

Das Rezept-TXT des `license-check`-Gates (feat-6, REQ-002): Zweck, Befehl, Parameter, Exit-Codes, Befund-Interpretation und Fix, CI-Job-Zuordnung.
