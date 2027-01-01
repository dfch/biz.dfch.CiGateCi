---
classification: null
created: '2026-12-29T09:32:03.951+01:00'
id: 26cbcf9c-d70b-489f-96d8-36437d6b50df
status: draft
type: txt
updated: '2026-12-31T23:53:16.692+01:00'
version: 1.0.0
---

# Recipe mutation-js-ts

Zweck: die Mutationstests des js-ts-Projekts mit Stryker (feat-6-gate-improvement-1-2-0,
task 150.130; REQ-008; das SpecMgrDemo-Modell, packs/js-ts/README.md). Ein OPT-IN-Rezept mit
einer NÄCHTLICHEN oder MANUELLEN Kadenz - KEIN per-PR-Gate (der Plan pinnt die Kadenz,
REQ-008; der Standard bringt das Rezept und ein konsumierendes Repository verdrahtet die
Kadenz in seine eigene CI - dieses Repository ist python-only, das Rezept besteht hier
leerlaufend). Das Rezept erkennt das js-ts-Projekt an der Wurzel des Repositorys (der
dead-code-Erkennungsmarker): package.json. Ein Repository ohne den Marker hat kein js-ts-
Projekt; das Rezept besteht mit einer informationalen Zeile (das dead-code-"no language"-
Muster).

Die Toolchain des js-ts-Pakets ist pnpm (das Paket dokumentiert sie): die
Locked-Installation (`pnpm install --frozen-lockfile --ignore-scripts`; die pnpm-lock.yaml
ist committet - das "Locked Restore" des GraphMgr-Modells). Das Rezept verifiziert zuerst,
dass das Paket Stryker trägt (@stryker-mutator/core - das Tool des js-ts-Pakets; die
Versionen sind die des Repositorys - das js-ts-Paket pinnt seine npm-Pakete in package.json
und pnpm-lock.yaml) und dass das Repository den Mutations-Lauf in stryker.config.json
verdrahtet (die Konfiguration trägt den mutierten Umfang, den Test-Runner und die
Berichtsdateien - das SpecMgrDemo-Modell; ein fehlender Tooling-Pin ist ein operationeller
Fehler mit Anleitung, nie ein stillers Bestehen). Es führt die Mutationstests aus:
`pnpm exec stryker run` (die Konfiguration macht den Bericht - das SpecMgrDemo-Modell
schreibt ihn in mutation-report/; das konsumierende Repository hält den Ordner ausser git).
Die Mutation-Score ist ein Mass der Testsuite, kein Gate des Pull-Requests: ein grüner Lauf
besteht, ein roter Lauf stoppt (Exit-Code 1).

## Command

```text
just mutation-js-ts
```

Das Rezept startet das Skript `tools/gates/mutation_js_ts.py` mit `uv run --frozen
python`.

## Parameters

Über das Rezept keine. Das Skript akzeptiert `--root DIR` (die Tests verwenden
Fixture-Bäume und zur Laufzeit gebaute Scratch-Repositories mit einem Fake-pnpm - das
Phasen-140-Muster).

## Exit codes

Der Haus-Vertrag 0/1/2.

- 0: der Stryker-Lauf ist grün (oder das Repository hat kein js-ts-Projekt - das Rezept
  besteht leerlaufend mit einer informationalen Zeile).
- 1: ein Befund - der Stryker-Lauf ist rot.
- 2: ein operationeller Fehler - pnpm fehlt, keine Lock-Datei, die Einbindung fehlt, eine
  fehlgeschlagene Installation.

## Findings and fix

Ein überlebender Mutant: die Tests verstärken (der Bericht nennt den Mutanten und die
Quelle). Ein roter Lauf: den Lauf-Fehler reparieren. Die Mutation-Score ist ein Mass der
Testsuite, kein Gate des Pull-Requests; die Kadenz ist nächtlich oder manuell.

## CI job mapping

KEIN eigener CI-Job - ein opt-in-Rezept auf einer nächtlichen oder manellen Kadenz, kein
per-PR-Gates (der Plan pinnt die Kadenz, REQ-008; die Adoption ist pro konsumierendem Repository, das den Schedule oder den manuellen Lauf in seine eigene CI verdrahtet).

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Aktualisierungen

<!-- Neuester Eintrag zuerst -- neue Einträge direkt unter diesem Kommentar einfügen. -->

### 2026-12-29 08:29:54.927+00:00 - Erstellt

Das Rezept-TXT des `mutation-js-ts`-Rezepts (feat-6, REQ-008): Zweck, Befehl, Parameter, Exit-Codes, Befund-Interpretation und Fix, CI-Job-Zuordnung.
