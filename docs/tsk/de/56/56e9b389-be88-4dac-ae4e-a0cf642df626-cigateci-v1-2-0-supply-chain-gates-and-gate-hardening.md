---
classification: null
created: '2026-12-28T18:54:39.495+01:00'
id: 56e9b389-be88-4dac-ae4e-a0cf642df626
status: active
type: tsk
updated: '2026-12-29T09:00:58.122+01:00'
version: 1.0.0
---

# CiGateCi v1.2.0 - Supply-Chain-Gates und Gate-Hardening

<!-- Kontext: Das v1.2.0-Arbeitspaket für den CI-Gate-Standard, angelegt beim feat-4-
Abschluss (2026-12-28). Es enthält (a) die Supply-Chain-Punkte, die aus dem v1.1.0-
Übergabe-TSK 8c408671-d0ee-4db7-bc97-a407203ee2d0 (Punkte 6-8) durch Entscheidung D20 von
feat-4-v1-1-0-betterleaks-gate-documentation verschoben wurden, (b) die Hardening-Befunde
der drei feat-4-Reviews, die als nicht blockierend offen blieben, (c) das Follow-up zu
dfch/biz.dfch.SpecMgr Issue #349 (die ss-Schreibweise in de.json) und (d) die
Gate-Erweiterung, die der Eigentümer am 2026-12-28 bestätigt hat (diagrams,
check-branch-flow, die Build-/Format-/Test-Gates pro Paket und die optionalen Tier-2-
Punkte). v1.1.0 ist veröffentlicht (Tag v1.1.0, das GitHub-Release mit dem Manifest-
Asset); die verpflichtende Gate-Menge ist unverändert. Der Eigentümer bestätigt die
offenen Bereichsentscheidungen vor den Supply-Chain-Punkten. Das dead-code-Gate ist durch
Eigentümerentscheid vom 2026-12-28 in den Umfang gekommen: standardmäßig blockierend,
Werkzeug pro Sprachpaket, SQL verschoben - die dead-code-Punkte unten tragen die
Entscheidungen. -->

- [x] Die offenen Bereichsentscheidungen mit dem Eigentümer vor den Supply-Chain-Punkten bestätigen: Das Opt-in-Modell für vuln-scan ist entschieden (D20) - die v1.2.0-Bündelung bestätigen und ob die contracts- und architecture-Pakete jetzt kommen oder verschoben bleiben (D5-Präzedenzfall)
- [x] SBOM-Erzeugung zu den Sprachpaketen hinzufügen (java: cyclonedx-maven-plugin; js-ts und python: cdxgen) - TSK 8c408671 Punkt 6
- [x] Ein vuln-scan-Gate hinzufügen, das OSV-Scanner über die SBOM mit einem Baseline-Level-Gate laufen lässt (das SpecMgrDemo-Modell) - Opt-in gemäß D20; die verpflichtende Menge bleibt offline und universell - TSK 8c408671 Punkt 7
- [x] Ein optionales license-check-Gate hinzufügen, das SBOM-Lizenzen gegen eine Liste erlaubter Lizenzen vergleicht - TSK 8c408671 Punkt 8
- [x] Ein dead-code-Gate hinzufügen: ein just-Rezept und ein CI-Job; das Gateskript tools/gates/dead_code.py erkennt die Sprachen des konsumierenden Repositorys und führt das konfigurierte Werkzeug pro Paket aus - python: vulture (die SpecMgr-Präzedenz), dotnet: roe dead-code, java: das PMD-unusedcode-Ruleset, js-ts: knip, lua: luacheck; SQL verschoben - kein praktikables Werkzeug
- [x] Das dead-code-Gate standardmäßig blockierend machen (Exit 1 bei einem Befund, kein WARN-Modus): Ein konsumierendes Repository entfernt einen Befund nur durch explizite Konfiguration - eine Whitelist/Unterdrückung pro Paket (packs/python/deadcode-whitelist, die Einstiegspunkte und Ignore-Globs von roe.json, die Ignores von knip.json, die PMD-Suppressions); die Gate-Tests folgen dem test-gates-Muster (gute und schlechte Beispiele unter tests/)
- [x] Die dead-code-Werkzeuge in tools/versions.env pinen (VULTURE_VERSION, ROE_VERSION, PMD_VERSION, KNIP_VERSION, LUACHECK_VERSION) und check-pins erweitern; jeder Installationspfad folgt den Pin-Regeln des Standards (eine gepinnte uvx-Version, ein gepinntes dotnet-tool-Manifest, eine gepinnte npm-Paketversion, ein digest-gepinntes Container-Image oder ein Download mit Prüfsumme)
- [ ] Das dead-code-Gate dokumentieren: das Rezept-TXT (en/de/fr), den Katalog-SET-Eintrag und die README-TXT-Varianten; das Unterdrückungsmodell pro Paket und die SQL-Verschiebung gehören in die Rezept-Dokumentation
- [x] Das diagrams-Gate hinzufügen: ein just-Rezept und ein CI-Job; das Gateskript rendert diagrams/**/*.puml offline im gepinnten PlantUML-Container (PLANTUML_IMAGE-Digest in tools/versions.env), vergleicht das Ergebnis mit den eingecheckten SVGs und schlägt bei einem veralteten oder verwaisten SVG fehl; ein Repository ohne Diagramme endet mit 0; render-diagrams ist der Builder, kein Gate (die Präzedenz von GraphMgr und SpecVwr)
- [x] Das check-branch-flow-Gate hinzufügen: ein just-Rezept und ein CI-Job mit pull_request_target; ein Pull Request nach main muss von einem release/*-Zweig dieses Repositorys kommen; es verhält sich fail-closed (Exit 2) ohne Event-Kontext oder GITHUB_TOKEN und besteht für andere Events und einen lokalen Lauf (die GraphMgr-Präzedenz)
- [x] Die Build-, Format- und Test-Gates pro Paket für die dotnet-, java- und js-ts-Pakete hinzufügen - das dotnet-Trio von GraphMgr als Modell (format-dotnet: dotnet format --verify-no-changes nach einem Lock-Restore; build: Lock-Restore, Release, Warnungen als Fehler; test-unit), mit der Werkzeugkette, die jedes Paket dokumentiert; python bleibt bei lint-python und test-gates
- [x] Das optionale coverage-Gate pro Paket hinzufügen (das SpecMgrDemo-Report-first-Modell: kein Schwellenwert bei der Übernahme, der Schwellenwert wird aus der gemessenen Baseline gesetzt; JaCoCo für java, Vitest v8 für js-ts, coverage.py für python, coverlet für dotnet)
- [x] Die optionalen Property-Test-Rezepte pro Paket hinzufügen (das SpecMgrDemo-Modell: jqwik für java, fast-check für js-ts)
- [x] Das optionale breaking-changes-Gate hinzufügen (oasdiff gegen den OpenAPI-Vertrag; nur für ein konsumierendes Repository, das einen Vertrag trägt - das SpecMgrDemo-Modell)
- [x] Die optionalen Mutation-Test-Rezepte pro Paket hinzufügen (das SpecMgrDemo-Modell: PIT für java, Stryker für js-ts; nächtlicher oder manueller Rhythmus, kein per-PR-Gate)
- [x] Die NOTICE- und Lizenz-Attributionsprüfung in die license-check-Richtung einarbeiten (das SpecMgr-Modell: die NOTICE listet die direkten Laufzeit-Abhängigkeiten; für die AGPL-Familien-Repositorys)
- [x] commit-check um die optionalen SpecVwr-Regeln erweitern (die Feature-id als Commit-Scope; kein Co-authored-by-Trailer für KI-Assistenten)
- [ ] Den REUSE-Annotations-Bereich bei den Dateien halten, die keinen Header tragen können: Die packs/**-Annotation schrumpft auf die Paket-READMEs, wenn ein Paket ein Gateskript trägt (das Skript bekommt einen eigenen SPDX-Header); die reuse-lint-Rezept-Dokumentation hält die Regel fest - reuse lint bleibt die Per-Datei-Lizenzprüfung, die SPDX-Liste (reuse spdx) bleibt ein Release-Artefakt
- [ ] Die neuen Gates dokumentieren: die Rezept-TXTs (en/de/fr), die Katalog-SET-Einträge und die README-TXT-Varianten für die diagrams- und check-branch-flow-Gates, die Build-/Format-/Test-Gates pro Paket und die übernommenen optionalen Gates; jedes neue Gateskript folgt dem test-gates-Muster
- [ ] make-readme härten: alle drei Quellen validieren, bevor irgendeine kopiert wird (der atomare Build; Review-Verbesserung I2 des dritten feat-4-Reviews)
- [ ] Die verify-tools-Digest-Zweigtests hinzufügen (Tag löst mit passendem Digest auf, keine RepoDigests, abweichender Digest; die no-Docker- und malformed-pin-Skips sind abgedeckt - Review-Lücke)
- [ ] Das readme-source-Marker spezifisch machen (ein Token mit Doppeltpunkt oder strukturierte Quell-Metadaten) und bei Mehrdeutigkeit die betreffenden Dateipfade melden (Review-Code-Geruch)
- [ ] Ungültiges UTF-8 in tools/translation-languages.txt als unlesbare Konfiguration behandeln (GateError, Exit 2 - der Parser fängt OSError, aber nicht UnicodeDecodeError; Review-Lücke)
- [ ] Den Heading-Table-Probe des drift-Gates auf ValueError eingrenzen statt auf jede Exception (ein interner Resolver- oder Packaging-Fehler soll nicht zu einem informationellen Skip werden - Review-Code-Geruch)
- [ ] Die Quellsprache 'en' in tools/translation-languages.txt ablehnen (eine verpflichtete EN-Variante ist unsinnig - Review-Verbesserung)
- [ ] Optional: die make-readme-Design-Note-Wortlaut des feat-4-Plans mit dem Implementierungsvertrag angleichen (eine mehrdeutige Quelle liefert ebenfalls 1) - der feat-4-Plan ist historisch; die Korrektur nur einarbeiten, falls der Plan erneut bearbeitet wird
- [ ] Nachdem specmgr die ss-Schreibweise in der de-Heading-Tabelle ausliefert (dfch/biz.dfch.SpecMgr Issue #349) und ein specmgr-Versions-Bump landet: die zwei beibehaltenen sharp-s-SOP-Überschriften ("Sicherheit und Vorsichtsmaßnahmen") in den deutschen Übersetzungen auf ss umstellen und die de-Variante neu synchronisieren
- [ ] v1.2.0 veröffentlichen (just release 1.2.0)

## Kürzliche Aktualisierungen

<!-- Neuester Eintrag zuerst -- neue Einträge direkt unter diesem Kommentar einfügen. -->

### 2026-12-28T21:17:28.000Z - Gate-Erweiterungsumfang ergänzt

Der Eigentümer hat den Umfang bestätigt (2026-12-28): die Tier-1-Gates (diagrams,
check-branch-flow, die Build-/Format-/Test-Gates pro Paket) und die optionalen
Tier-2-Gates (coverage, Property-Tests, breaking-changes, mutation, die NOTICE-Prüfung,
die commit-check-Regeln) kommen in den v1.2.0-Umfang. Die elf
Gate-Erweiterungs-Punkte ergänzt; die SPDX-Frage geklärt: reuse-lint erzwingt bereits
die Per-Datei-Lizenzinformationen, der REUSE-Annotations-Bereich bleibt bei den Dateien,
die keinen Header tragen können, und die SPDX-Liste bleibt ein Release-Artefakt.

### 2026-12-28T21:07:03.000Z - Dead-Code-Umfang ergänzt

Der Eigentümer hat den Dead-Code-Umfang bestätigt (2026-12-28): Das Gate kommt zu v1.2.0,
standardmäßig blockierend mit expliziten Whitelists pro Paket, SQL verschoben. Die vier
Dead-Code-Punkte ergänzt - das Gate mit seinen Werkzeugen pro Paket (python: vulture,
dotnet: roe, java: PMD unusedcode, js-ts: knip, lua: luacheck), die
Blockierend/Whitelist-Semantik mit den test-gates-Tests, die versions.env-Pins mit
check-pins und die Dokumentation.

### 2026-12-28T17:52:58.000Z - Erstellt

Die v1.2.0-Aufgabenliste, angelegt beim feat-4-Abschluss: die Supply-Chain-Punkte, die aus
TSK 8c408671 (Punkte 6-8) durch Entscheidung D20 verschoben wurden, die Hardening-Befunde
der drei feat-4-Reviews, die als nicht blockierend offen blieben, und das de.json-ss-Follow-
up (dfch/biz.dfch.SpecMgr Issue #349). Noch ist nichts implementiert - dies ist die
Übergabe an einen künftigen Agenten.
