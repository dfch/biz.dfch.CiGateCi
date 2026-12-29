---
classification: null
created: '2026-12-29T09:31:40.642+01:00'
id: b57a2d0f-33bc-495e-9785-b5fa1695fa32
status: draft
type: txt
updated: '2026-12-29T09:31:40.642+01:00'
version: 1.0.0
---

# Gate test-java

Zweck: die Unit-Tests des java-Projekts bestehen (feat-6-gate-improvement-1-2-0, task
140.120; REQ-007; das GraphMgr-dotnet-Trio als Modell, packs/java/README.md). Das Gate
erkennt das java-Projekt an der Wurzel des Repositorys (die dead-code-Erkennungsmarker):
pom.xml -> der Maven-Anker; build.gradle oder build.gradle.kts -> ein Gradle-Marker. Ein
Repository ohne Marker hat kein java-Projekt; das Gate besteht mit einer informationalen
Zeile (das dead-code-"no language"-Muster).

Die Toolchain des java-Pakets ist der Maven-Wrapper (`./mvnw` pinnt Maven; das Paket
dokumentiert ihn). Ein Gradle-Marker ohne pom.xml stoppt das Gate (Exit-Code 2): das Paket
dokumentiert den Maven-Wrapper, und das Gate führt nie einen Aufruf aus, den es nicht
dokumentiert - ein Gradle-Repository passt das Rezept an (packs/java/README.md).

Der Test-Lauf ist `./mvnw --batch-mode --no-transfer-progress test` (das test-unit-Rezept
des java-Pakets; die JUnit Platform führt die JUnit- und jqwik-Tests der pom aus - das
SpecMgrDemo-Modell).

## Command

```text
just test-java
```

Das Rezept startet das Gate-Skript `tools/gates/test_java.py` mit `uv run --frozen
python`.

## Parameters

Über das Rezept keine. Das Skript akzeptiert `--root DIR` (die Tests verwenden
Fixture-Bäume und zur Laufzeit gebaute Scratch-Repositories).

## Exit codes

Der Haus-Vertrag 0/1/2.

- 0: die Unit-Tests bestehen (oder das Repository hat kein java-Projekt - das Gate besteht
  leerlaufend mit einer informationalen Zeile).
- 1: ein Befund - ein Test scheitert.
- 2: ein operationeller Fehler - ein nur-Gradle-Repository, kein Maven-Wrapper, der Lauf
  konnte nicht laufen.

## Findings and fix

Den scheiternden Test (oder den Code, den er testet) reparieren. Ein Repository ohne
java-Projekt besteht leerlaufend - das Gate ist für ein konsumierendes Repository, das eines
trägt.

## CI job mapping

Der CI-Job `test-java` führt `just test-java` mit einem Timeout von 15 Minuten aus; die
Job-ID ist der Rezeptname. Der Job gehört zu ci.yml; er besteht leerlaufend in einem
Repository ohne java-Projekt.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Aktualisierungen

<!-- Neuester Eintrag zuerst -- neue Einträge direkt unter diesem Kommentar einfügen. -->

### 2026-12-29 08:29:54.927+00:00 - Erstellt

Das Rezept-TXT des `test-java`-Gates (feat-6, REQ-007): Zweck, Befehl, Parameter, Exit-Codes, Befund-Interpretation und Fix, CI-Job-Zuordnung.
