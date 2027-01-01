---
classification: null
created: '2026-12-29T09:31:18.400+01:00'
id: 47ebe658-ed52-44cd-bdbd-3a73143611ef
status: draft
type: txt
updated: '2026-12-31T23:53:17.113+01:00'
version: 1.0.0
---

# Gate vuln-scan

Zweck: die bekannten Verwundbarkeiten in den Abhängigkeiten (feat-6-gate-improvement-1-2-0,
task 120.110; REQ-002): OSV-Scanner über die SBOM-Dateien mit dem SpecMgrDemo-Baseline-
Level-Gate. Das Gate ist OPT-IN gemäss Entscheidung D20: die verpflichtenden neun Gates
bleiben offline und universell; dieses Gate braucht das Netzwerk (api.osv.dev und den
Checksummen-Download des Scanners; OSV_SCANNER_VERSION/OSV_SCANNER_SHA256, Linux x86_64).
Es liest die SBOM-Dateien build/sbom/*.cdx.json von `just sbom` (das Rezept hat sbom als
Voraussetzung, also sind die Dateien neu) und die Baseline tools/security/osv-baseline.txt
(eine Zeile pro akzeptiertem Befund: die OSV-Kennung und das Paket,
`<id> <name>@<version>`; die Datei muss existieren, auch wenn sie keine Zeile hat). Das
Level-Gate (die SpecMgrDemo-Semantik): ein Critical- oder High-Befund stoppt in jedem Fall
(Exit-Code 1), auch wenn die Baseline eine Zeile dafür hat (eine Baseline-Zeile dieser
Level ist ein Fehler des Features); ein Befund, der nicht in der Baseline ist, stoppt
(Exit-Code 1); eine Baseline-Zeile ohne Befund mehr ist eine Warnung (Exit-Code 0); ein
Tool-Fehler stoppt (Exit-Code 1 - fail closed). Das Level eines Befunds ist der CVSS-Basis-
Score der Gruppe (max_severity: 9.0+ Critical, 7.0-8.9 High, 4.0-6.9 Medium, unter 4.0
Low), die Datenbank-Etikette hebt es, wenn sie höher ist; der Bericht wird in eine
temporäre Datei geschrieben und NICHT im Repository gespeichert (das Repository behält nur
Zählwerte und Befund-Kennungen).

## Command

```text
just vuln-scan
```

Das Rezept startet das Gate-Skript `tools/gates/vuln_scan.py` mit `uv run --frozen
python`, nach der `sbom`-Voraussetzung.

## Parameters

Über das Rezept keine. Das Skript akzeptiert `--root DIR` (die Tests verwenden
Fixture-Bäume). Die Umgebungsvariable OSV_SCANNER_BIN nennt eine andere Scanner-Binary und
überspringt den Download (die Test-Naht).

## Exit codes

Die Abweichung vom Haus-Vertrag 0/1/2, gepinnt durch REQ-002 (Entscheidung D23(c)): das
Gate schlägt FEHLER GESCHLOSSEN (fail closed) und endet mit 1 in jedem Fehlermodus - es
endet nie mit 2.

- 0: das Level-Gate bestanden - kein Befund oder jeder Befund ist in der Baseline und
  keiner ist Critical oder High (alte Baseline-Zeilen warnen; die Baseline kann kleiner
  werden).
- 1: das Gate stoppt - ein Critical- oder High-Befund, ein Befund, der nicht in der
  Baseline ist, oder ein beliebiger Fehlermodus: ein Tool-Fehler, eine fehlende Eingabe
  (der SBOM-Ordner, die Baseline-Datei), ein Download mit einer anderen Checksumme, ein
  leeres SBOM, eine falsche oder doppelte Baseline-Zeile, eine Verwundbarkeit, die keine
  Gruppe nennt. Die Meldungen auf stderr sagen, welcher Stopp es war.

## Findings and fix

Das Gate gibt die Befunde mit dem Level, der Kennung, dem Paket und dem Zustand (baseline
oder NEW) aus; es gibt keinen Beratungs-Text aus. Ein Critical- oder High-Befund stoppt in
jedem Fall: die Abhängigkeit reparieren oder aktualisieren, sonst bleibt der Stopp bestehen.
Ein neuer Befund, der nicht Critical oder High ist: mit einer Baseline-Zeile
`<OSV-Kennung> <paket>@<version>` in tools/security/osv-baseline.txt akzeptieren (eine
Eigentümer-Entscheidung) oder die Abhängigkeit reparieren. Eine alte Baseline-Zeile (die
Warnung): die Zeile entfernen. Eine Baseline-Zeile für einen Critical- oder High-Befund ist
ein Fehler des Features: sie entfernen (die Baseline darf keine Zeile dieser Level haben).

## CI job mapping

Der CI-Job `vuln-scan` führt `just vuln-scan` mit einem Timeout von 20 Minuten aus (das
Netzwerk: api.osv.dev und der Scanner-Download); die Job-ID ist der Rezeptname. Das Gate ist
opt-in per D20: Ein konsumierendes Repository aktiviert es in seiner eigenen justfile und
CI (Rezept-only-Adoption, kein Standard-Schalter); die verpflichtende Menge bleibt offline
und universell.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Aktualisierungen

<!-- Neuester Eintrag zuerst -- neue Einträge direkt unter diesem Kommentar einfügen. -->

### 2026-12-29 08:29:54.927+00:00 - Erstellt

Das Rezept-TXT des `vuln-scan`-Gates (feat-6, REQ-002): Zweck, Befehl, Parameter, Exit-Codes, Befund-Interpretation und Fix, CI-Job-Zuordnung.
