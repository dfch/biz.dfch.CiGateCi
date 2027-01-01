---
classification: null
created: '2026-12-27T20:39:25.452+01:00'
id: acf6bf2c-3863-4884-b951-fc65b509c10d
status: draft
type: sop
updated: '2026-12-29T10:45:11.239+01:00'
version: 1.1.0
---

# Adoptieren des CI-Gate-Standards

## Zweck

Diese SOP beschreibt, wie ein Repository den CI-Gate-Standard adoptiert: ein neues
Repository erzeugt aus der biz.dfch.CiGateCi-Vorlage, und ein bestehendes Repository
migriert zum Skeleton. Das Ergebnis ist ein Repository, dessen CI die verpflichtende
Gate-Menge ausführt, jedes Gate als ein `just`-Rezept, mit jedem Werkzeug gepinnt und mit
adoptiertem Marker.

## Umfang

Diese SOP behandelt die Adoptierungsschritte für ein neues und für ein bestehendes
Repository. Sie wiederholt nicht den Standard selbst (siehe die CI-Gate-Standard-SOP) und
nicht die Innerheiten der Sprachpakete.

## Definitionen

- Skeleton: das selbstprüfende Repository, das biz.dfch.CiGateCi bereitstellt.
- Marker: das vendierte Manifest plus `tools/standard.env`, das Drift erkennt.
- Paket: ein Sprachpaket unter `packs/` (python, dotnet, java, js-ts, sql, lua, cpp).

## Rollen und Verantwortlichkeiten

### Endverantwortlich

Der Eigentümer des adoptierenden Repositorys.

### Durchführend

- Der Maintainer des adoptierenden Repositorys oder der für es handelnde Coding-Agent.

### Unterstützend

- biz.dfch.CiGateCi: das Skeleton, die Gate-Skripte, die Pakete und die Versionstabelle.

### Konsultiert

- Keine.

### Informiert

- Keine.

## Sicherheit und Vorsichtsmassnahmen

- Jedes Gate lokal ausführen (`just <gate>`), bis es grün ist, bevor ein Pull Request
  geöffnet wird.
- Die Commits einer Migration konventionell halten; das `commit-check`-Gate lehnt den Rest
  ab.
- Jede akzeptierte Abweichung vom Marker in `tools/standard-deviations.txt` dokumentieren,
  statt eine kopierte Gate-Datei stillschweigend zu bearbeiten.

## Ablauf

### Step 1: neues Repository - aus der Vorlage erzeugen

Das Repository aus der biz.dfch.CiGateCi-Vorlage erzeugen (das template-repo-Feature). Das
erzeugte Repository trägt das Skeleton: die justfile, die Gate-Skripte, die Marker-Dateien
und den CI-Workflow.

### Step 2: die Sprache festlegen

Die vom Repository benötigten Pakete hinzufügen (`packs/python`, `packs/dotnet`, `packs/java`, `packs/js-ts`, `packs/sql`), ihre Gates in die justfile einbinden und die
Interpreter- und Toolchain-Versionen in `tools/versions.env` setzen.

### Step 3: die Versionen angleichen

`tools/versions.env` auf den empfohlenen Satz aus der Versionstabelle des TXT setzen -
der vollständige v1.2.0-Satz: die 26 Schlüssel, die `check-pins` verlangt (die neun des
v1.1.0-Satzes plus die 17 v1.2.0-Pins von feat-6, Entscheidungen D23-D26) - und
`just check-pins` ausführen, bis er besteht.

### Step 4: bestehendes Repository - migrieren

Das Skeleton (justfile, `tools/gates/`, die Marker-Dateien, den CI-Workflow und die
Setup-Action) in das Repository kopieren, die Pfade und die Sprache anpassen und die alten
Gate-Mechanismen entfernen.

### Step 5: die Hooks installieren

`pre-commit install` ausführen, damit der commit-msg-Hook (Conventional Commits) aktiv ist.
Die Hooks rufen nur die just-Rezepte auf.

### Step 6: den Marker adoptieren

Das Manifest der adoptierten Standard-Version vendieren, es in `tools/standard.env` pinnen
und `just check-standard` ausführen, bis es besteht.

### Step 7: die Gates als Pflicht-Checks festlegen

Die Gate-Jobs als Pflicht-Checks in die Branch-Schutz-Regelwerke aufnehmen (ein
Eigentümerschritt auf der Forge).

### Step 8: verifizieren

Jedes Gate lokal ausführen, bis es grün ist, dann einen Pull Request öffnen; der CI-Lauf
ist die Verifizierung (Task 120.140 von feat-1 ist genau dieser Schritt).

## Zugehörige Artefakte

### SOPs

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard

## Weitere Informationen

Das Skeleton, die Gate-Skripte und die Pakete liegen in biz.dfch.CiGateCi. Die empfohlenen
Tool-Versionen stehen in der Versionstabelle des TXT, das die CI-Gate-Standard-SOP
begleitet.

## Aktualisierungen

### 2026-12-29 09:44:31.185+00:00 - Der Versionssatz von v1.2.0

Step 3 benennt den vollständigen v1.2.0-Satz: die Versionstabelle des TXT und
`tools/versions.env` führen die 26 Schlüssel, die `check-pins` verlangt (die neun des
v1.1.0-Satzes plus die 17 v1.2.0-Pins von feat-6, Entscheidungen D23-D26); die feat-6-
Review-Fix-Runde (Befund E1) hat den TXT an die Datei angeglichen, ein Adoptierer, der
dieser SOP folgt, besteht `check-pins`.

### 2026-12-27 15:45:50.752+00:00 - Erstellt

Die Adoptierungs-Checklisten-SOP: wie ein neues Repository aus der Vorlage erzeugt wird und
wie ein bestehendes Repository zum selbstprüfenden Skeleton migriert.
