---
classification: null
created: '2026-12-28T18:54:39.495+01:00'
id: 56e9b389-be88-4dac-ae4e-a0cf642df626
status: draft
type: tsk
updated: '2026-12-28T18:54:39.495+01:00'
version: 1.0.0
---

# CiGateCi v1.2.0 - Supply-Chain-Gates und Gate-Hardening

<!-- Kontext: Das v1.2.0-Arbeitspaket für den CI-Gate-Standard, angelegt beim feat-4-
Abschluss (2026-12-28). Es enthält (a) die Supply-Chain-Punkte, die aus dem v1.1.0-
Übergabe-TSK 8c408671-d0ee-4db7-bc97-a407203ee2d0 (Punkte 6-8) durch Entscheidung D20 von
feat-4-v1-1-0-betterleaks-gate-documentation verschoben wurden, (b) die Hardening-Befunde
der drei feat-4-Reviews, die als nicht blockierend offen blieben, und (c) das Follow-up zu
dfch/biz.dfch.SpecMgr Issue #349 (die ss-Schreibweise in de.json). v1.1.0 ist
veröffentlicht (Tag v1.1.0, das GitHub-Release mit dem Manifest-Asset); die verpflichtende
Gate-Menge ist unverändert. Der Eigentümer bestätigt die offenen Bereichsentscheidungen vor
den Supply-Chain-Punkten. -->

- [ ] Die offenen Bereichsentscheidungen mit dem Eigentümer vor den Supply-Chain-Punkten bestätigen: Das Opt-in-Modell für vuln-scan ist entschieden (D20) - die v1.2.0-Bündelung bestätigen und ob die contracts- und architecture-Pakete jetzt kommen oder verschoben bleiben (D5-Präzedenzfall)
- [ ] SBOM-Erzeugung zu den Sprachpaketen hinzufügen (java: cyclonedx-maven-plugin; js-ts und python: cdxgen) - TSK 8c408671 Punkt 6
- [ ] Ein vuln-scan-Gate hinzufügen, das OSV-Scanner über die SBOM mit einem Baseline-Level-Gate laufen lässt (das SpecMgrDemo-Modell) - Opt-in gemäß D20; die verpflichtende Menge bleibt offline und universell - TSK 8c408671 Punkt 7
- [ ] Ein optionales license-check-Gate hinzufügen, das SBOM-Lizenzen gegen eine Liste erlaubter Lizenzen vergleicht - TSK 8c408671 Punkt 8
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

### 2026-12-28T17:52:58.000Z - Erstellt

Die v1.2.0-Aufgabenliste, angelegt beim feat-4-Abschluss: die Supply-Chain-Punkte, die aus
TSK 8c408671 (Punkte 6-8) durch Entscheidung D20 verschoben wurden, die Hardening-Befunde
der drei feat-4-Reviews, die als nicht blockierend offen blieben, und das de.json-ss-Follow-
up (dfch/biz.dfch.SpecMgr Issue #349). Noch ist nichts implementiert - dies ist die
Übergabe an einen künftigen Agenten.
