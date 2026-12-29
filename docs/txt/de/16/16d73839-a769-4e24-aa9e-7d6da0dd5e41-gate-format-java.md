---
classification: null
created: '2026-12-29T09:31:40.525+01:00'
id: 16d73839-a769-4e24-aa9e-7d6da0dd5e41
status: draft
type: txt
updated: '2026-12-29T09:31:40.525+01:00'
version: 1.0.0
---

# Gate format-java

Zweck: der Java-Code folgt dem Formatter, den die pom einbindet (feat-6-gate-improvement-1-2-0,
task 140.120; REQ-007; das GraphMgr-dotnet-Trio als Modell, packs/java/README.md). Das Gate
erkennt das java-Projekt an der Wurzel des Repositorys (die dead-code-Erkennungsmarker):
pom.xml -> der Maven-Anker; build.gradle oder build.gradle.kts -> ein Gradle-Marker. Ein
Repository ohne Marker hat kein java-Projekt; das Gate besteht mit einer informationalen
Zeile (das dead-code-"no language"-Muster).

Die Toolchain des java-Pakets ist der Maven-Wrapper (`./mvnw` pinnt Maven; das Paket
dokumentiert ihn). Ein Gradle-Marker ohne pom.xml stoppt das Gate (Exit-Code 2): das Paket
dokumentiert den Maven-Wrapper, und das Gate führt nie einen Aufruf aus, den es nicht
dokumentiert - ein Gradle-Repository passt das Rezept an (packs/java/README.md).

Die Format-Prüfung führt die Spotless-Prüfung aus (`./mvnw --batch-mode
--no-transfer-progress spotless:check`); das Gate verifiziert zuerst, dass die pom
com.diffplug.spotless:spotless-maven-plugin referenziert (das roe-manifest-Präzedenz: ein
fehlender Tooling-Pin ist ein operationeller Fehler mit Anleitung, nie ein stiller
Bestand). Das Gate ändert nie eine Datei: es scheitert (Exit-Code 1), wenn der Formatter
etwas ändern würde.

## Command

```text
just format-java
```

Das Rezept startet das Gate-Skript `tools/gates/format_java.py` mit `uv run --frozen
python`.

## Parameters

Über das Rezept keine. Das Skript akzeptiert `--root DIR` (die Tests verwenden
Fixture-Bäume und zur Laufzeit gebaute Scratch-Repositories).

## Exit codes

Der Haus-Vertrag 0/1/2.

- 0: der Code folgt dem Formatter (oder das Repository hat kein java-Projekt - das Gate
  besteht leerlaufend mit einer informationalen Zeile).
- 1: ein Befund - der Formatter würde etwas ändern.
- 2: ein operationeller Fehler - ein nur-Gradle-Repository, kein Maven-Wrapper, der
  Formatter nicht eingebunden, die Prüfung konnte nicht laufen.

## Findings and fix

`./mvnw spotless:apply` ausführen, um den Formatter anzuwenden, die Änderungen prüfen und
committen. Ein Repository ohne java-Projekt besteht leerlaufend - das Gate ist für ein
konsumierendes Repository, das eines trägt.

## CI job mapping

Der CI-Job `format-java` führt `just format-java` mit einem Timeout von 15 Minuten aus;
die Job-ID ist der Rezeptname. Der Job gehört zu ci.yml; er besteht leerlaufend in einem
Repository ohne java-Projekt.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Aktualisierungen

<!-- Neuester Eintrag zuerst -- neue Einträge direkt unter diesem Kommentar einfügen. -->

### 2026-12-29 08:29:54.927+00:00 - Erstellt

Das Rezept-TXT des `format-java`-Gates (feat-6, REQ-007): Zweck, Befehl, Parameter, Exit-Codes, Befund-Interpretation und Fix, CI-Job-Zuordnung.
