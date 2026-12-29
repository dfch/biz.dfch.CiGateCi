---
classification: null
created: '2026-12-29T09:31:40.692+01:00'
id: cc050d7f-b146-49a6-b657-c60741944bdc
status: draft
type: txt
updated: '2026-12-29T09:31:40.692+01:00'
version: 1.0.0
---

# Gate format-js-ts

Zweck: der JavaScript-/TypeScript-Code folgt der Format-Prüfung des Projekts (feat-6-gate-
improvement-1-2-0, task 140.120; REQ-007; das GraphMgr-dotnet-Trio als Modell,
packs/js-ts/README.md). Das Gate erkennt das js-ts-Projekt an der Wurzel des Repositorys
(der dead-code-Erkennungsmarker): package.json. Ein Repository ohne den Marker hat kein
js-ts-Projekt; das Gate besteht mit einer informationalen Zeile (das dead-code-"no
language"-Muster).

Die Toolchain des js-ts-Pakets ist pnpm (das Paket dokumentiert sie).

Das Gate macht die Locked-Installation (`pnpm install --frozen-lockfile --ignore-scripts`;
die Lock-Datei pnpm-lock.yaml ist committet - das "Locked Restore" des GraphMgr-Modells) und
führt dann die Format-Prüfung des Projekts aus: `pnpm run format:check`. Das Gate
verifiziert zuerst, dass package.json das `format:check`-Skript trägt (jeden Formatter -
prettier oder einen anderen - den das konsumierende Repository einbindet; das
roe-manifest-Präzedenz: ein fehlender Tooling-Pin ist ein operationeller Fehler mit
Anleitung, nie ein stiller Bestand). Das Gate ändert nie eine Datei: es scheitert (Exit-Code
1), wenn die Prüfung etwas ändern würde.

## Command

```text
just format-js-ts
```

Das Rezept startet das Gate-Skript `tools/gates/format_js_ts.py` mit `uv run --frozen
python`.

## Parameters

Über das Rezept keine. Das Skript akzeptiert `--root DIR` (die Tests verwenden
Fixture-Bäume und zur Laufzeit gebaute Scratch-Repositories mit einem Fake-pnpm - das
Phasen-140-Muster).

## Exit codes

Der Haus-Vertrag 0/1/2.

- 0: der Code folgt der Format-Prüfung (oder das Repository hat kein js-ts-Projekt - das
  Gate besteht leerlaufend mit einer informationalen Zeile).
- 1: ein Befund - die Prüfung würde etwas ändern.
- 2: ein operationeller Fehler - pnpm fehlt, keine Lock-Datei, das Skript nicht eingebunden,
  die Installation fehlgeschlagen.

## Findings and fix

Den Formatter ausführen, den das Repository einbindet (zum Beispiel `pnpm run format`), die
Änderungen prüfen und committen. Ein Repository ohne js-ts-Projekt besteht leerlaufend - das
Gate ist für ein konsumierendes Repository, das eines trägt.

## CI job mapping

Der CI-Job `format-js-ts` führt `just format-js-ts` mit einem Timeout von 15 Minuten aus;
die Job-ID ist der Rezeptname. Der Job gehört zu ci.yml; er besteht leerlaufend in einem
Repository ohne js-ts-Projekt.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Aktualisierungen

<!-- Neuester Eintrag zuerst -- neue Einträge direkt unter diesem Kommentar einfügen. -->

### 2026-12-29 08:29:54.927+00:00 - Erstellt

Das Rezept-TXT des `format-js-ts`-Gates (feat-6, REQ-007): Zweck, Befehl, Parameter, Exit-Codes, Befund-Interpretation und Fix, CI-Job-Zuordnung.
