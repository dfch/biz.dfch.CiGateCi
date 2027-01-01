---
classification: null
created: '2026-12-29T09:31:53.556+01:00'
id: a77f9ca5-4608-4ba9-bbfe-2982196b0ab0
status: draft
type: txt
updated: '2026-12-31T23:53:17.216+01:00'
version: 1.0.0
---

# Gate coverage-java

Zweck: der Abdeckungsbericht des java-Pakets mit JaCoCo, REPORT-FIRST (feat-6-gate-
improvement-1-2-0, task 150.100; REQ-008; das SpecMgrDemo-Report-First-Modell,
packs/java/README.md). Das Gate erkennt das java-Projekt an der Wurzel des Repositorys (die
dead-code-Erkennungsmarker): pom.xml -> der Maven-Anker; build.gradle oder build.gradle.kts
-> ein Gradle-Marker. Ein Repository ohne Marker hat kein java-Projekt; das Gate besteht mit
einer informationalen Zeile (das dead-code-"no language"-Muster). Die Toolchain des
java-Pakets ist der Maven-Wrapper (`./mvnw` pinnt Maven; das Paket dokumentiert ihn); ein
Gradle-Marker ohne pom.xml stoppt das Gate (Exit-Code 2), wie beim java-Trio.

Ein Lauf von `./mvnw` startet die JaCoCo-Ziele (JACOCO_VERSION von tools/versions.env, die
Pinning-Regel der java-Paket-Maven-Plugins - das CYCLONEDX_MAVEN_PLUGIN_VERSION-Muster; das
SpecMgrDemo-Coverage-Backend-Modell): prepare-agent, die Phase test (die Unit-Tests des
Projekts), report. Der Lauf muss grün sein: eine rote Suite stoppt das Gate (Exit-Code 1).
Es erstellt den Bericht (das Lieferergebnis): target/site/jacoco/ (index.html und
jacoco.xml - das konsumierende Repository hält den Ordner ausser git, durch target/) und gibt
die LINE- und BRANCH-Zahlen des Bericht-Elements aus.

REPORT-FIRST (der Plan, REQ-008): kein Schwellenwert bei der Adoption. Ein konsumierendes
Repository setzt den Schwellenwert aus seiner gemessenen Basislinie: eine Zeile
`java <Prozent>` in tools/coverage/thresholds.txt; mit einem Schwellenwert scheitert
das Gate (Exit-Code 1), wenn die gemessene Zeilen-Abdeckung darunter liegt. Ohne eine Zeile
erstellt das Gate den Bericht und besteht.

## Command

```text
just coverage-java
```

Das Rezept startet das Gate-Skript `tools/gates/coverage_java.py` mit `uv run --frozen
python`.

## Parameters

Über das Rezept keine. Das Skript akzeptiert `--root DIR` (die Tests verwenden
Fixture-Bäume und zur Laufzeit gebaute Scratch-Repositories).

## Exit codes

Der Haus-Vertrag 0/1/2.

- 0: der Bericht ist erstellt (der Lauf ist grün; der Schwellenwert ist erfüllt oder es ist
  kein Schwellenwert gesetzt - report-first bei der Adoption).
- 1: ein Befund - die Suite ist rot (ein Compile- oder ein Test-Fehlschlag) oder die
  Abdeckung liegt unter dem konfigurierten Schwellenwert.
- 2: ein operationeller Fehler - kein Maven-Wrapper, ein nur-Gradle-Repository, der Lauf
  konnte nicht laufen (Abhängigkeitsauflösung, ein JaCoCo-Agent- oder
  Plugin-Ausführungsfehler, ein Wrapper-Fehler - die Klassifizierung von Entscheidung
  D31), der Bericht wurde nicht erstellt, eine falsche thresholds-Datei.

## Findings and fix

Ein roter Lauf: die scheiternden Tests reparieren. Eine Abdeckung unter dem Schwellenwert:
die Abdeckung erhöhen oder die Schwellenwert-Zeile in tools/coverage/thresholds.txt senken
(eine Eigentümer-Entscheidung, gesetzt aus der gemessenen Basislinie). Ohne eine
Schwellenwert-Zeile meldet das Gate nur.

## CI job mapping

Der CI-Job `coverage-java` führt `just coverage-java` mit einem Timeout von 15 Minuten
aus; die Job-ID ist der Rezeptname. Der Job gehört zu ci.yml; er besteht leerlaufend in
einem Repository ohne java-Projekt.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Aktualisierungen

<!-- Neuester Eintrag zuerst -- neue Einträge direkt unter diesem Kommentar einfügen. -->

### 2026-12-29 09:44:31.185+00:00 - Die Klassifizierung des Maven-Laufs

Die Exit-Abschnitte haben Dok und Code angeglichen (feat-6-Review-Fix-Runde, Befund B1):
eine rote Suite (ein Compile- oder ein Test-Fehlschlag) ist ein Befund (Exit 1); ein
operationelles Scheitern des Laufs (Abhängigkeitsauflösung, ein JaCoCo-Agent- oder
Plugin-Ausführungsfehler, ein Wrapper-Fehler - die Klassifizierung von Entscheidung D31)
ist Exit 2.

### 2026-12-29 08:29:54.927+00:00 - Erstellt

Das Rezept-TXT des `coverage-java`-Gates (feat-6, REQ-008): Zweck, Befehl, Parameter, Exit-Codes, Befund-Interpretation und Fix, CI-Job-Zuordnung.
