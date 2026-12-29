---
classification: null
created: '2026-12-29T09:32:03.771+01:00'
id: 423e762d-262e-420e-ad1b-7b7979874041
status: draft
type: txt
updated: '2026-12-29T10:46:06.818+01:00'
version: 1.0.0
---

# Recipe property-test-java

Zweck: die Property-Tests des java-Projekts mit jqwik (feat-6-gate-improvement-1-2-0, task
150.110; REQ-008; das SpecMgrDemo-Modell, packs/java/README.md). Ein OPT-IN-Rezept, kein
per-PR-Gate: der Plan nennt die Property-Tests Rezepte; ein konsumierendes Repository, das
sie adoptiert, führt sie auf der Kadenz aus, die es wählt (das nächtliche oder manuelle Kadenz-
Modell der mutation-Rezepte). Das Rezept erkennt das java-Projekt an der Wurzel des
Repositorys (die dead-code-Erkennungsmarker): pom.xml -> der Maven-Anker; build.gradle oder
build.gradle.kts -> ein Gradle-Marker. Ein Repository ohne Marker hat kein java-Projekt; das
Rezept besteht mit einer informationalen Zeile (das dead-code-"no language"-Muster) - dieses
Repository trägt kein java-Projekt, das Rezept besteht hier leerlaufend.

Die Toolchain des java-Pakets ist der Maven-Wrapper (`./mvnw` pinnt Maven; das Paket
dokumentiert ihn); ein Gradle-Marker ohne pom.xml stoppt das Rezept (Exit-Code 2).

Das Rezept verifiziert zuerst, dass die pom jqwik trägt (das Property-Test-Tool des
java-Pakets; das roe-manifest-Präzedenz: ein fehlender Tooling-Pin ist ein operationeller
Fehler mit Anleitung, nie ein stillers Bestehen). Es führt die Property-Tests aus:
`./mvnw --batch-mode --no-transfer-progress test -Dtest=*PropertyTest` (die
SpecMgrDemo-Konvention: die Property-Test-Klassen tragen das PropertyTest-Suffix, und
surefire führt das benannte Muster aus; die jqwik-Engine der JUnit Platform führt sie aus).

## Command

```text
just property-test-java
```

Das Rezept startet das Skript `tools/gates/property_test_java.py` mit `uv run --frozen
python`.

## Parameters

Über das Rezept keine. Das Skript akzeptiert `--root DIR` (die Tests verwenden
Fixture-Bäume und zur Laufzeit gebaute Scratch-Repositories).

## Exit codes

Der Haus-Vertrag 0/1/2.

- 0: die Property-Tests bestehen (oder das Repository hat kein java-Projekt - das Rezept
  besteht leerlaufend mit einer informationalen Zeile).
- 1: ein Befund - ein Property-Test scheitert oder der Lauf findet die Property-Tests nicht.
- 2: ein operationeller Fehler - kein Maven-Wrapper, ein nur-Gradle-Repository, jqwik
  nicht eingebunden, der Lauf konnte nicht laufen (Abhängigkeitsauflösung, ein
  Plugin-Ausführungsfehler, ein Wrapper-Fehler - die Klassifizierung von Entscheidung
  D31).

## Findings and fix

Ein scheiternder Property-Test: den Code oder die Property reparieren (das falsifizierte
Beispiel nennt die Eingabe). Ein Lauf, der keine Property-Tests findet: die
PropertyTest-Namenskonvention der Klassen prüfen. Ein Repository ohne java-Projekt besteht
leerlaufend - das Rezept ist für ein konsumierendes Repository, das eines trägt.

## CI job mapping

KEIN eigener CI-Job - ein opt-in-Rezept auf einer nächtlichen oder manellen Kadenz, kein
per-PR-Gate (der Plan pinnt die Kadenz, REQ-008; die Adoption ist pro konsumierendem
Repository, das den Schedule oder den manuellen Lauf in seine eigene CI verdrahtet).

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Aktualisierungen

<!-- Neuester Eintrag zuerst -- neue Einträge direkt unter diesem Kommentar einfügen. -->

### 2026-12-29 09:44:31.185+00:00 - Die Klassifizierung des Maven-Laufs

Die Exit-Abschnitte haben Dok und Code angeglichen (feat-6-Review-Fix-Runde, Befund B1):
ein scheiternder Property-Test oder ein Lauf ohne Property-Tests ist ein Befund (Exit 1);
ein operationelles Scheitern des Laufs (Abhängigkeitsauflösung, ein Plugin-Ausführungs-
fehler, ein Wrapper-Fehler - die Klassifizierung von Entscheidung D31) ist Exit 2.

### 2026-12-29 08:29:54.927+00:00 - Erstellt

Das Rezept-TXT des `property-test-java`-Rezepts (feat-6, REQ-008): Zweck, Befehl, Parameter, Exit-Codes, Befund-Interpretation und Fix, CI-Job-Zuordnung.
