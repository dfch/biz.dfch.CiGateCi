---
classification: null
created: '2026-12-29T09:32:03.894+01:00'
id: 0fdf1d83-72af-4a35-a1a9-119f3cb46c95
status: draft
type: txt
updated: '2026-12-31T23:53:16.610+01:00'
version: 1.0.0
---

# Recipe mutation-java

Zweck: die Mutationstests des java-Projekts mit PIT (feat-6-gate-improvement-1-2-0, task
150.130; REQ-008; das SpecMgrDemo-Modell, packs/java/README.md). Ein OPT-IN-Rezept mit einer
NÄCHTLICHEN oder MANUELLEN Kadenz - KEIN per-PR-Gate (der Plan pinnt die Kadenz, REQ-008;
der Standard bringt das Rezept und ein konsumierendes Repository verdrahtet die Kadenz in
seine eigene CI - dieses Repository trägt kein java-Projekt, das Rezept besteht hier
leerlaufend). Das Rezept erkennt das java-Projekt an der Wurzel des Repositorys (die
dead-code-Erkennungsmarker): pom.xml -> der Maven-Anker; build.gradle oder build.gradle.kts
-> ein Gradle-Marker. Ein Repository ohne Marker hat kein java-Projekt; das Rezept besteht
mit einer informationalen Zeile (das dead-code-"no language"-Muster).

Die Toolchain des java-Pakets ist der Maven-Wrapper (`./mvnw` pinnt Maven; das Paket
dokumentiert ihn); ein Gradle-Marker ohne pom.xml stoppt das Rezept (Exit-Code 2).

Ein Lauf von `./mvnw` startet das PIT-Ziel (PIT_VERSION von tools/versions.env, die
Pinning-Regel der java-Paket-Maven-Plugins - das CYCLONEDX_MAVEN_PLUGIN_VERSION-Muster; das
SpecMgrDemo-Mutation-Backend-Modell): die Phase test-compile, dann
`org.pitest:pitest-maven:<version>:mutationCoverage`. PIT mutiert die kompilierten Klassen
des Moduls und führt die Ziel-Tests der pom auf jedem Mutanten aus. Der Lauf muss grün sein:
ein roter Lauf stoppt das Rezept (Exit-Code 1). Es erstellt den Bericht (das Lieferergebnis):
target/pit-reports/ (index.html und mutations.xml - die PIT-Standards; das konsumierende
Repository hält den Ordner ausser git, durch target/) und gibt die Mutations-Zahlen des XML-
Berichts aus. Ein Projekt ohne Test-Source-Rots wird von PIT übersprungen: der Lauf ist grün
ohne einen Bericht, und das Rezept gibt eine informationale Zeile aus (die Bericht-Kadenz
braucht die Tests des Moduls; packs/java/README.md dokumentiert die pom-Einbindung).

## Command

```text
just mutation-java
```

Das Rezept startet das Skript `tools/gates/mutation_java.py` mit `uv run --frozen
python`.

## Parameters

Über das Rezept keine. Das Skript akzeptiert `--root DIR` (die Tests verwenden
Fixture-Bäume und zur Laufzeit gebaute Scratch-Repositories).

## Exit codes

Der Haus-Vertrag 0/1/2.

- 0: der PIT-Lauf ist grün (oder das Repository hat kein java-Projekt - das Rezept besteht
  leerlaufend mit einer informationalen Zeile). Ein grüner Lauf ohne Bericht ist ein
  Bestand, kein Fehler: ein Projekt ohne Test-Source-Roots wird von PIT übersprungen, und
  das Rezept gibt eine informationale Zeile aus (Entscheidung D31, Review-Fix E3 - die
  Bericht-Cadenz benötigt die Tests des Moduls; packs/java/README.md dokumentiert die
  pom-Einbindung).
- 1: ein Befund - der PIT-Lauf ist rot (die Ziel-Tests scheitern ohne Mutation).
- 2: ein operationeller Fehler - kein Maven-Wrapper, ein nur-Gradle-Repository, der Lauf
  konnte nicht laufen (Abhängigkeitsauflösung, ein Plugin-Ausführungsfehler wie das nicht
  eingebundene Test-Bibliotheks-Plugin, ein Wrapper-Fehler - die Klassifizierung von
  Entscheidung D31), der PIT-Bericht ist nicht lesbar.

## Findings and fix

Ein überlebender Mutant: die Tests verstärken (der Bericht nennt den Mutanten und das
Modul). Ein roter Lauf: den Lauf-Fehler reparieren. Die Mutation-Score ist ein Mass der
Testsuite, kein Gate des Pull-Requests; die Kadenz ist nächtlich oder manuell.

## CI job mapping

KEIN eigener CI-Job - ein opt-in-Rezept auf einer nächtlichen oder manellen Kadenz, kein
per-PR-Gates (der Plan pinnt die Kadenz, REQ-008; die Adoption ist pro konsumierendem Repository, das den Schedule oder den manuellen Lauf in seine eigene CI verdrahtet).

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Aktualisierungen

<!-- Neuester Eintrag zuerst -- neue Einträge direkt unter diesem Kommentar einfügen. -->

### 2026-12-29 09:44:31.185+00:00 - Der Exit-Vertrag des grünen Laufs ohne Bericht

Die Exit-Abschnitte haben Dok und Code angeglichen (feat-6-Review-Fix-Runde, Befunde E3/
B1): ein grüner PIT-Lauf ohne Bericht ist ein Bestand mit informationaler Zeile (ein
Projekt ohne Test-Source-Roots wird von PIT übersprungen - der implementierte Vertrag,
Entscheidung D31), und ein operationelles Scheitern des Laufs (Abhängigkeitsauflösung, ein
Plugin-Ausführungsfehler, ein Wrapper-Fehler - die Klassifizierung von Entscheidung D31)
ist Exit 2, kein Befund.

### 2026-12-29 08:29:54.927+00:00 - Erstellt

Das Rezept-TXT des `mutation-java`-Rezepts (feat-6, REQ-008): Zweck, Befehl, Parameter, Exit-Codes, Befund-Interpretation und Fix, CI-Job-Zuordnung.
