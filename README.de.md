---
classification: null
created: '2026-12-27T20:39:54.848+01:00'
id: 58d81483-dcb0-439b-ac3c-b047dc272131
status: draft
type: txt
updated: '2027-01-01T06:59:42.006+01:00'
version: 1.0.0
---

# biz.dfch.CiGateCi

<!-- readme-source: Diese Datei ist die Quelle von README.md, README.de.md und
README.fr.md. Die generierten Kopien nicht bearbeiten; dieses TXT bearbeiten und
`just make-readme` ausführen (Entscheidung D18). -->

Der hauseigene Standard für CI-Gates und das selbstprüfende Skeleton, das ihn
implementiert. Dieses Repository ist sein eigener erster Adoptierer: Jedes von ihm
definierte Gate läuft hier, in CI und lokal, durch dasselbe `just`-Rezept.

Der Standard ist sprachunabhängig. Er prüft Java-, C++, C#-, Python-, JS/TS-, Lua- und
SQL-Repositorys; die CI-Werkzeuge, die er steuert, müssen nicht in der Sprache des
Repositorys geschrieben sein, das sie prüfen.

## The contract in one paragraph

Jedes Repository hat eine `justfile` an seiner Wurzel. Jedes Gate ist ein `just`-Rezept.
Jeder CI-Job führt genau ein `just <recipe>` aus, und die Job-ID ist der Gate-Name.
Gate-Logik lebt in Repository-Skripten unter `tools/gates/`, niemals in Workflow-YAML.
`tools/versions.env` ist die einzige Quelle der Wahrheit für Tool-Versionen, und ein
`check-pins`-Gate erzwingt, dass jede Stelle, an der eine Version wiederholt wird, mit ihr
übereinstimmt. Actions werden auf vollständige Commit-SHAs gepinnt, Container nach
Digest, heruntergeladene Binaries nach Checksumme. Die CI prüft ihr Setup selbst.

## Layout

| Pfad | Inhalt |
|---|---|
| `justfile` | Die kanonischen Gate-Rezepte; ein Rezept pro Gate |
| `tools/versions.env` | Die einzige Quelle der Wahrheit für Tool-Versionen |
| `tools/gates/` | Die kanonischen Gate-Skripte und ihre Tests |
| `tools/standard.env`, `tools/standard-manifest.json` | Der Marker: adoptierte Standard-Version und ihr Manifest |
| `packs/` | Sprachpakete: python, dotnet, java, js-ts, sql; lua (Referenz); cpp (zurückgestellt) |
| `.github/workflows/` | Die CI: ein Job pro Gate |
| `.github/actions/setup/` | Die composite Setup-Action (uv + just, gepinnt) |
| `docs/` | Nur SpecMgr-Dokumente: die zwei SOPs, das Versionstabelle-TXT, die TSK, die 44 Rezept-TXTs, der Katalog-SET und das README-TXT |
| `.specmgr/feat/` | Die Feature-Pläne |
| `README.md`, `README.de.md`, `README.fr.md` | Erzeugt aus den README-TXT-Varianten: byte-identische Vollkopien (Entscheidung D18) |

## Adoption

Dieses Repository ist ein GitHub-Template-Repository, und `v1.0.0` ist die erste
veröffentlichte Version. Ein neues Repository wird aus der Vorlage erzeugt und kann die
Gates sofort ausführen. Ein bestehendes Repository adoptiert den Standard durch seine
eigene Migrations-Feature; die Adoptierungs-Checkliste ist die SOP "Adopting the CI Gate
Standard" unter `docs/`. Drift ist die Verantwortung des konsumierenden Repositorys: Es
vendiert das Marker-Manifest der adoptierten Version, und das blockierende
`check-standard`-Gate erkennt Drift.

## Running the gates

Der lokale Gate-Lauf ist die verpflichtenden neun - `validate`, `commit-check`,
`check-pins`, `check-sudo`, `check-workflows`, `workflow-scan`, `secret-scan`,
`reuse-lint`, `check-standard` - plus `lint-python`, `test-gates`,
`check-translation-drift`, `check-translation-coverage` und `check-readme`. just einmalig
installieren (`uv tool install rust-just==1.60.0`, das gepinnte JUST_VERSION; CI
installiert uv und just über die Setup-Action), dann die Rezepte aus der
Repository-Wurzel ausführen:

```text
just validate
just commit-check
just check-pins
just check-sudo
just check-workflows
just workflow-scan
just secret-scan
just reuse-lint
just check-standard
just lint-python
just test-gates
just check-translation-drift
just check-translation-coverage
just check-readme
```

Grün bedeutet Exit 0 ohne Befunde; CI führt dieselben Rezepte aus, eines pro Job, und die
Job-ID ist der Gate-Name. Zwei Lesarten sind besonders: `check-translation-drift` und
`check-translation-coverage` enden mit 0 in ihrem Standard-WARN-Modus - die WARN-Zeilen
lesen (sie melden Drift der Übersetzungen und Veraltung; fehlende und verwaiste
Varianten); und der README-Mechanismus ist ein Paar - `just make-readme` baut die
generierten READMEs aus den README-TXT-Varianten, `just check-readme` verifiziert, dass
die committeten Kopien byte-identisch damit übereinstimmen. `verify-tools` ist eine
Diagnose mit umgebungsabhängigen Ergebnissen (sie beweist die installierten
Tool-Versionen gegen `tools/versions.env`); sie ist nicht Teil des lokalen Laufs - ihr
CI-Job beweist sie.

Die Ergänzungen aus v1.2.0 laufen genauso - ein Rezept pro Gate, die Job-ID ist der
Gate-Name: `dead-code` (die per-Paket-Dead-Code-Tools, blocking by default), `diagrams`
(die committeten SVG-Renders; ein Repository ohne Diagramme besteht),
`check-branch-flow` (ein Pull-Request nach main kommt von einem `release/*`-Branch;
lokale Läufe bestehen), die neun paketweisen Trio-Rezepte
(`format-`/`build-`/`test-dotnet`, `-java`, `-js-ts`), die vier Coverage-Rezepte
(`coverage-python`, `coverage-java`, `coverage-js-ts`, `coverage-dotnet` -
report-first, kein Schwellenwert bei der Adoption) und `breaking-changes` (der
OpenAPI-Vertrag; nur wo ein Vertrag existiert). Ein per-Paket-Gate besteht leerlaufend mit
einer informationalen Zeile, wenn das Repository kein Projekt seines Pakets trägt (dieses
Repository ist python-only). Die Supply-Chain-Rezepte `sbom` (der Builder), `vuln-scan`
und `license-check` sind opt-in gemäss Entscheidung D20 und brauchen das Netzwerk;
`vuln-scan` und `license-check` sind adoptierte Gates mit einem eigenen CI-Job, `sbom` ist
ihr Builder und hat keinen, und `render-diagrams` ist der Builder des diagrams-Gates.
`property-test-java`, `property-test-js-ts`, `mutation-java` und `mutation-js-ts` sind
opt-in-Rezepte auf nächtlicher oder maneller Kadenz - keiner der vier hat einen eigenen
CI-Job (der Plan verankert ihre Kadenz; die Adoption und die Kadenz sind je
verbraucherrepository).

## Catalog

Die rezeptscharfe Referenz - Zweck, Befehl, Parameter, Exit-Codes, Befund-Interpretation
und Fix sowie die CI-Job-Zuordnung der 44 öffentlichen Rezepte - ist der Katalog-SET:

SET 45ec586c-36ab-4c44-b2cb-dc7d79ba5bd7: CI Gate Catalog

## Status

Veröffentlicht: `v1.0.0` (der Tag und das GitHub-Release mit dem Marker-Manifest).
`v1.1.0` trägt den betterleaks Secret-Scan, die Gate-Dokumentation (ein TXT pro Rezept,
der Katalog-SET, die generierten READMEs) und die de/fr-Übersetzungen; es bringt das
Marker-Manifest durch den Eigentümer-Schritt `just release 1.1.0` (Manifest, Tag,
GitHub-Release-Asset). Ab `v1.2.1` braucht ein Release zwei Eigentümer-Schritte:
`just release-prepare <version>` auf einem `release/*`-Branch (Manifest, Pin,
Release-Commit) und nach dem Merge nach `main` `just release-publish <version>` auf
`main` (Tag, GitHub-Release-Asset) - Tags kommen nur von `main`. Siehe
`.specmgr/feat/feat-4-v1-1-0-betterleaks-gate-documentation/README.md` für den Plan, das
Entscheidungsprotokoll und die Aufgabenliste, und die Adoptierungs-SOP unter `docs/`, wie
man adoptiert.

## License

MIT. Siehe `LICENSE`, `LICENSES/MIT.txt` und `REUSE.toml`.

## Related documents

- SET 45ec586c-36ab-4c44-b2cb-dc7d79ba5bd7: CI Gate Catalog
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions
- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- SOP acf6bf2c-3863-4884-b951-fc65b509c10d: Adopting the CI Gate Standard

## Aktualisierungen

<!-- Neuester Eintrag zuerst -- neue Einträge direkt unter diesem Kommentar einfügen. -->

### 2026-12-29 09:44:31.185+00:00 - Der CI-Job-Satz des Quickstarts

Der Satz des Quickstarts "keiner der Builder und der opt-in-Rezepte hat einen eigenen
CI-Job" widersprach dem vorherigen Satz (feat-6-Review-Fix-Runde, Befund E5): `vuln-scan`
und `license-check` sind opt-in UND haben CI-Jobs. Der Satz unterscheidet jetzt die
adoptierten Supply-Chain-Gates (CI-Jobs) von den Buildern (`sbom`, `render-diagrams`,
keine Jobs) und den Property-/Mutation-Rezepten (nächtliche oder manuelle Kadenz, keine
Jobs).

### 2026-12-29 08:34:00.000+00:00 - Der Rezept-Satz von v1.2.0

Der "running the gates"-Quickstart trägt die Gates aus v1.2.0 (das Supply-Chain-Trio,
dead-code, diagrams, check-branch-flow, die paketweisen Trio-Rezepte, die Coverage-Rezepte,
breaking-changes und die opt-in property/mutation-Rezepte); der Katalog-Abschnitt und die
Layout-Zeilen zählen die 44 öffentlichen Rezepte (feat-6, task 170.120).

### 2026-12-27 19:31:00.000+00:00 - Erstellt

Das README-TXT (feat-4, REQ-004; Entscheidung D18): der README-Inhalt des Repositorys,
der "running the gates"-Quickstart und der Katalog-Verweis; make-readme kopiert es
byte-identisch nach README.md, README.de.md und README.fr.md.
