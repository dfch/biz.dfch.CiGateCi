---
classification: null
created: '2026-12-29T09:31:53.746+01:00'
id: 41cec6bd-3373-4a2b-bd12-aa9447c631b5
status: draft
type: txt
updated: '2026-12-29T09:31:53.746+01:00'
version: 1.0.0
---

# Gate breaking-changes

Zweck: die brechenden Änderungen des OpenAPI-Vertrags mit oasdiff (feat-6-gate-improvement-1-
2-0, task 150.120; REQ-008; das SpecMgrDemo-Modell; Entscheidung D26). Das Gate läuft NUR,
wo ein konsumierendes Repository einen Vertrag trägt (Standard contracts/openapi.yaml): ein
Repository ohne einen besteht leerlaufend mit einer informationalen Zeile (dieses Repository
trägt keinen - das Gate besteht hier leerlaufend, das dead-code-"no language"-Muster). Es
vergleicht den Vertrag mit der Merge-Basis des Ziel-Branches (--base, sonst $GITHUB_BASE_REF
eines Pull-Requests als `origin/<ref>`, sonst origin/dev: ein Pull-Request nach dev
vergleicht mit dev, ein Release-Pull-Request nach main mit main - das SpecMgrDemo-justfile-
Modell): Weder die Basis noch HEAD hat den Vertrag -> der leerlaufende Bestand; die Basis hat
keinen und HEAD einen -> der Pull-Request fügt den Vertrag hinzu, das Gate besteht; die Basis
hat einen und HEAD nicht -> ein gelöschter Vertrag ist eine brechende Änderung der ganzen
Schnittstelle, das Gate stoppt (Exit-Code 1); beide haben ihn -> der Vergleich läuft.

Der Vergleich trägt die SpecMgrDemo-Policy VOLLSTÄNDIG (Entscheidung D26): oasdiff ist ein
Checksummen-Download (OASDIFF_VERSION/OASDIFF_SHA256 von tools/versions.env; Linux x86_64
nur; OASDIFF_BIN nennt eine andere Binary und überspringt die Installation - die Test-Naht).
Die Severity-Level-Datei (tools/breaking/oasdiff-severity-levels.txt) setzt das Level err für
die Entfernungen einer Antwort-Eigenschaft, einer Antwort und eines Enum-Werts einer Antwort.
Das Gate führt `oasdiff breaking <base> <revision> --fail-on ERR` in einem neuen leeren
Ordner ohne die OASDIFF_*-Variablen aus (eine Repository-Konfigurationsdatei kann die
Prüfung nicht abschalten). Für jeden Eintrag der Ignore-Datei
(tools/breaking/breaking-changes-ignore.txt; vier Elemente pro Zeile
`<METHOD> <path> <die Änderung> | <Ursache> | #<Issue> | <Release>`) startet es oasdiff
nochmal mit diesem einen Eintrag; die Änderungen, die wegfallen, sind die, die der Eintrag
ignoriert (das Gate verwendet das Matching von oasdiff, nicht seine eigene Kopie der Regel).
Eine Änderung des Levels error, die kein Eintrag ignoriert, stoppt das Gate (Exit-Code 1).
Wenn mindestens ein Eintrag verwendet wird, muss `info.version` der Revision höher sein als
die der Basis (Semantic Versioning 2.0.0 Rangfolge; Basis 0.x: die minor muss steigen, Basis
1.x: die major muss steigen). Ein Eintrag, der auf keine Änderung passt, ist eine WARNUNG
(Eigentümer entfernt ihn).

## Command

```text
just breaking-changes
```

Das Rezept startet das Gate-Skript `tools/gates/breaking_changes.py` mit `uv run --frozen
python`.

## Parameters

`*args`, an das Skript weitergegeben: `--root DIR`, `--base REF` (die Basis des
Vergleichs), `--contract PATH` (der Vertragspfad relativ zum Repository), `--ignore PATH`
(die Ignore-Datei), `--severity-levels PATH` (die Severity-Level-Datei).

## Exit codes

Der Haus-Vertrag 0/1/2.

- 0: bestanden - kein Vertrag (der leerlaufende Bestand), der Pull-Request fügt den Vertrag
  hinzu, keine brechende Änderung oder jede brechende Änderung ist ignoriert mit einem
  Versions-Anstieg (alte Einträge warnen).
- 1: ein Stopp - eine brechende Änderung, die kein Eintrag ignoriert, ein verwendeter Eintrag
  mit einer Version, die nicht steigt, eine Ignore-Datei, die nicht korrekt ist, ein
  gelöschter Vertrag.
- 2: das Gate kann nicht entscheiden - eine Basis, die nicht existiert oder keine Merge-Basis
  mit HEAD hat, eine fehlende ignore- oder severity-Datei, oasdiff, das eine Datei nicht lesen
  kann oder dessen Ergebnisse widersprüchlich sind.

## Findings and fix

Die Stopp-Meldung nennt die Änderung und die Zeile, die der Eigentümer der Ignore-Datei
hinzufügen kann (das Vier-Element-Element); eine akzeptierte brechende Änderung braucht
auch, dass die Vertragsversion (`info.version`) steigt. Ein alter Eintrag (keine Änderung
passt zu ihm) ist eine Warnung: den Eintrag aus tools/breaking/breaking-changes-ignore.txt
entfernen.

## CI job mapping

Der CI-Job `breaking-changes` führt `just breaking-changes` in ci.yml mit fetch-depth: 0
aus (die Merge-Basis braucht die Historie, das commit-check-Präzedenz) und einem Timeout von
20 Minuten (der erste Lauf lädt das Checksummen-oasdiff herunter); die Job-ID ist der
Rezeptname. Das Gate läuft nur, wo das Repository einen Vertrag trägt.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Aktualisierungen

<!-- Neuester Eintrag zuerst -- neue Einträge direkt unter diesem Kommentar einfügen. -->

### 2026-12-29 08:29:54.927+00:00 - Erstellt

Das Rezept-TXT des `breaking-changes`-Gates (feat-6, REQ-008): Zweck, Befehl, Parameter, Exit-Codes, Befund-Interpretation und Fix, CI-Job-Zuordnung.
