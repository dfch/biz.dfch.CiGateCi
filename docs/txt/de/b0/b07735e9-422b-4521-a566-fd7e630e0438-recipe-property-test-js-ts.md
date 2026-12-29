---
classification: null
created: '2026-12-29T09:32:03.832+01:00'
id: b07735e9-422b-4521-a566-fd7e630e0438
status: draft
type: txt
updated: '2026-12-29T09:32:03.832+01:00'
version: 1.0.0
---

# Recipe property-test-js-ts

Zweck: die Property-Tests des js-ts-Projekts mit fast-check (feat-6-gate-improvement-1-2-0,
task 150.110; REQ-008; das SpecMgrDemo-Modell, packs/js-ts/README.md). Ein OPT-IN-Rezept,
kein per-PR-Gate: der Plan nennt die Property-Tests Rezepte; ein konsumierendes Repository,
das sie adoptiert, führt sie auf der Kadenz aus, die es wählt (das nächtliche oder manuelle
Kadenz-Modell der mutation-Rezepte). Das Rezept erkennt das js-ts-Projekt an der Wurzel des
Repositorys (der dead-code-Erkennungsmarker): package.json. Ein Repository ohne den Marker
hat kein js-ts-Projekt; das Rezept besteht mit einer informationalen Zeile (das dead-code-"no
language"-Muster) - dieses Repository ist python-only, das Rezept besteht hier leerlaufend.

Die Toolchain des js-ts-Pakets ist pnpm (das Paket dokumentiert sie): die
Locked-Installation (`pnpm install --frozen-lockfile --ignore-scripts`; die pnpm-lock.yaml
ist committet - das "Locked Restore" des GraphMgr-Modells). Das Rezept verifiziert zuerst,
dass das Paket fast-check trägt (das Property-Test-Tool des js-ts-Pakets) und dass das
Repository seine Property-Tests in das `test:property`-Skript verdrahtet (das Trio-
Präzedenz: das Repository verdrahtet seine eigene Einbindung - wie die format:check- und
build-Skripte; ein fehlender Tooling-Pin ist ein operationeller Fehler mit Anleitung, nie
ein stillers Bestehen). Es führt die Property-Tests aus: `pnpm run test:property` (der
Vitest-Lauf der Property-Test-Dateien, mit fast-check als Property-Bibliothek - das
SpecMgrDemo-Modell führt die Property-Tests durch Vitest aus).

## Command

```text
just property-test-js-ts
```

Das Rezept startet das Skript `tools/gates/property_test_js_ts.py` mit `uv run --frozen
python`.

## Parameters

Über das Rezept keine. Das Skript akzeptiert `--root DIR` (die Tests verwenden
Fixture-Bäume und zur Laufzeit gebaute Scratch-Repositories mit einem Fake-pnpm - das
Phasen-140-Muster).

## Exit codes

Der Haus-Vertrag 0/1/2.

- 0: die Property-Tests bestehen (oder das Repository hat kein js-ts-Projekt - das Rezept
  besteht leerlaufend mit einer informationalen Zeile).
- 1: ein Befund - ein Property-Test scheitert.
- 2: ein operationeller Fehler - pnpm fehlt, keine Lock-Datei, die Einbindung fehlt, eine
  fehlgeschlagene Installation.

## Findings and fix

Ein scheiternder Property-Test: den Code oder die Property reparieren (das falsifizierte
Beispiel nennt die Eingabe). Ein Repository ohne js-ts-Projekt besteht leerlaufend - das
Rezept ist für ein konsumierendes Repository, das eines trägt.

## CI job mapping

KEIN eigener CI-Job - ein opt-in-Rezept auf einer nächtlichen oder manellen Kadenz, kein
per-PR-Gate (der Plan pinnt die Kadenz, REQ-008; die Adoption ist pro konsumierendem
Repository, das den Schedule oder den manuellen Lauf in seine eigene CI verdrahtet).

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Aktualisierungen

<!-- Neuester Eintrag zuerst -- neue Einträge direkt unter diesem Kommentar einfügen. -->

### 2026-12-29 08:29:54.927+00:00 - Erstellt

Das Rezept-TXT des `property-test-js-ts`-Rezepts (feat-6, REQ-008): Zweck, Befehl, Parameter, Exit-Codes, Befund-Interpretation und Fix, CI-Job-Zuordnung.
