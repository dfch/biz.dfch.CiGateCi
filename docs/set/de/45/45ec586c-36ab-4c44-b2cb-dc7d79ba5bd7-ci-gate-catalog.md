---
classification: null
created: '2026-12-27T20:40:00.220+01:00'
id: 45ec586c-36ab-4c44-b2cb-dc7d79ba5bd7
status: draft
type: set
updated: '2026-12-28T06:34:13.303+01:00'
version: 1.1.0
---

# CI-Gate-Katalog

## Beschreibung

Der Katalog indexiert jedes öffentliche just-Rezept von biz.dfch.CiGateCi (feat-4,
REQ-002 und REQ-003): ein Rezept-TXT pro Rezept, gelistet in den Elementen unten in
justfile-Reihenfolge. Jedes Rezept-TXT trägt den Zweck des Rezepts, seinen exakten
Befehl wie er aus der Repository-Wurzel ausgeführt wird, seine Parameter, seine
Exit-Codes unter dem Gate-Vertrag (0 bestanden, 1 Befunde, 2 kann nicht entscheiden, mit
den rezeptspezifischen Abweichungen), die Interpretation seiner Befunde und den Fix sowie
seine CI-Job-Zuordnung. Jedes später ergänzte Rezept bekommt hier ebenfalls ein TXT.

Die Dokumente, auf die der Katalog sich stützt, werden unten in "Related documents"
getypt zitiert: die empfohlene Tool-Versionstabelle, der Standard selbst und die
Adoptierungs-Checkliste.

### How to add a gate

Das Hausmuster, folgend der CI-Gate-Standard-SOP:

1. Das Gate-Skript in `tools/gates/`, folgend `_lib.py`: der gemeinsame Exit-Code-Vertrag
   (0 bestanden, 1 mindestens ein Befund, 2 das Gate kann nicht entscheiden), GateError
   für den kann-nicht-entscheiden-Pfad und die run/uvx-Helfer; eine `--root DIR`-Naht,
   wenn das Gate gegen Fixture-Bäume testbar ist.
2. Das justfile-Rezept: ein Rezept pro Gate, der Rezeptname ist der Gate-Name; CI-Jobs
   führen genau `just <recipe>` aus mit der Job-ID gleich dem Rezept.
3. Der CI-Job in `.github/workflows/ci.yml`: Checkout mit persist-credentials false
   (fetch-depth 0, wo das Gate die Historie liest), die Setup-Action, ein Run-Schritt.
4. Die Tests mit guten und schlechten Fixtures unter `tests/`: jedes eigene Gate besteht
   auf gut und scheitert auf schlecht (das test-gates-Rezept beweist es).
5. Das Rezept-TXT in en/de/fr unter `docs/txt/` (die Elemente unten tragen das en-TXT;
   die Varianten teilen seine id) und der Katalogeintrag hier.
6. Die Manifest-Regenerierung, wenn eine manifest-abgedeckte Datei sich geändert hat
   (`just make-manifest --write`, der gedruckte sha256 in `tools/standard.env`), damit
   check-standard am Phasen-Übergang grün bleibt.

### The check-standard deviations and refresh flow

Der Marker-Flow eines konsumierenden Repositorys (feat-1, REQ-006): das vendierte
Manifest `tools/standard-manifest.json` wird per sha256 in `tools/standard.env` gepinnt
(STANDARD_MANIFEST_SHA256); akzeptierte Abweichungen vom vendierten Manifest werden eins
pro Zeile in `tools/standard-deviations.txt` gelistet - eine dort gelistete abweichende
Datei warnt statt zu scheitern, und eine gelistete Datei ohne weitere Drift ist eine
veraltete-Abweichungswarnung (entfernen). Zum Refresh nach einer Standard-Änderung:
`just make-manifest --write` regeneriert das Manifest und druckt das neue
STANDARD_MANIFEST_SHA256 - in `tools/standard.env` eintragen; beim Tagging wiederholt das
Rezept `just release <version>` die Regenerierung, pinnt das Manifest, committet, taggt
und erstellt das GitHub-Release mit dem Manifest-Asset.

### Related documents

- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions
- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- SOP acf6bf2c-3863-4884-b951-fc65b509c10d: Adopting the CI Gate Standard

## Elemente

- TXT ac9a5292-77b4-4078-b414-d7527ca3072a: Rezept default
- TXT 8d569ccd-0d92-4e1e-87f4-5857e51d357a: Gate validate
- TXT 65ba0fb9-4d13-48a8-befd-b160b7f69139: Gate commit-check
- TXT 7a2f8b1d-e22b-4a37-bb31-874d4ecb3157: Gate check-pins
- TXT 2eff1f9b-f17c-4195-904f-32a51edd9ba8: Gate check-sudo
- TXT 122b6622-e21e-43a9-ac42-2814912da75a: Gate check-workflows
- TXT e8a902ed-d76d-4f79-aa4a-5904e8ccbd3e: Gate workflow-scan
- TXT 156c507d-dc17-4b0c-aca4-f9bac9786d2b: Gate secret-scan
- TXT 9fdd05c8-1c77-45a6-84b4-18f1f4a41198: Gate reuse-lint
- TXT a94845e1-355c-4968-afb1-070a6a4e263a: Gate check-standard
- TXT 10c22903-2e00-4a76-858f-6311a6dd61f1: Gate check-translation-drift
- TXT b890f876-3b8c-4bb8-a4fd-4a1718f68f89: Gate check-translation-coverage
- TXT 1dd12723-58d7-48e3-85f7-769f0467b883: Rezept verify-tools
- TXT 2bc46cec-a7b8-424e-acb2-5b143bbff76c: Gate check-readme
- TXT fa584463-c850-4c8f-98cb-20941c5730db: Rezept lint-python
- TXT ccb455aa-1259-47c6-9bd0-533c6ca89126: Rezept test-gates
- TXT 8d14531a-1802-42de-a6b3-f88d11bac171: Rezept make-manifest
- TXT fea671ae-d6fe-4308-b01a-ee3470f8d060: Rezept make-readme
- TXT 3d71192e-ee2c-413d-85d9-82e752af4df9: Rezept release
