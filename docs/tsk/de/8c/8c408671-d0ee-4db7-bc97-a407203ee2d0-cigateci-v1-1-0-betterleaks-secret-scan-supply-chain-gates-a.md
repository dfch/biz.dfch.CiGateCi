---
classification: null
created: '2026-12-27T20:39:49.097+01:00'
id: 8c408671-d0ee-4db7-bc97-a407203ee2d0
status: done
type: tsk
updated: '2026-12-28T18:55:03.913+01:00'
version: 1.0.0
---

# CiGateCi v1.1.0 - betterleaks Secret-Scan, Supply-Chain-Gates und Gate-Dokumentation

<!-- Kontext: Ein künftiger Agent implementiert diese Liste; der Eigentümer bestätigt die
offenen Entscheidungen. Der Standard wurde als v1.0.0 ausgeliefert
(feat-1-ci-gate-standard, Entscheidungen D1-D14).

WARUM BETTERLEAKS. gitleaks ist feature-eingefroren (seit 2026-05-21 nur
Sicherheitspatches, keine neuen Regeln; aktuell v8.30.1). betterleaks v2.0.3 (stabil
2026-12-16, MIT, vom Autor von gitleaks, finanziert von Aikido) ist der Nachfolger:
höhere Recall-Rate (98,6 % vs. 70,4 % auf CredData; 12/12 vs. 10/12 in einem
Seeded-Test), weniger False Positives, schneller und ein offizielles,
cosign-signiertes Container-Image ghcr.io/betterleaks/betterleaks:v2 - was zum
digest-gepinnten Container-Modell des Standards passt. LlmOps
feat-135-offline-code-scanners nutzt bereits betterleaks über MegaLinter v10.2.0. Die
secret-scan-Prüfung dieses Repo fährt gitleaks als digest-gepinnten Container, offline
(--network none), ohne eigene Konfiguration, der Wechsel ist hier also billig;
SpecMgrDemo trägt eine gitleaks.toml + Baseline und bräuchte eine
Konfigurationskonvertierung (v2 verwirft .gitleaks.toml; allowlist wird
prefilter/filter).

SUPPLY CHAIN. Der Standard hat secret-scan (Secrets in der Historie) und reuse-lint
(Datei-Header), aber nichts für Abhängigkeits-Schwachstellen oder
Abhängigkeits-Lizenzen - die Lücke, die SpecMgrDemo schliesst (vuln-scan über
OSV-Scanner, license-check, sbom). CI hat Netzwerk für api.osv.dev (anders als der
Offline-Stack von feat-135, der SCA bewusst ausschliesst).

DOKUMENTATION. Es gibt keine Operators-Referenz pro Gate; die SOP nennt die Regeln des
Standards, nicht wie man jedes Gate ausführt und interpretiert.

ENTSCHEIDUNGEN. D15 (vorgeschlagen): secret-scan wechselt zu betterleaks v2, direkt
aufgerufen (ein digest-gepinnter Container, nicht über MegaLinter - der Standard pinnt
jedes Werkzeug direkt), im Offline-Erkennungsmodus (kein -v/--validate, was
Zugangsdaten an Anbieter sendet), mit --redact und Exit 1 bei einem Befund. OFFEN für
den Eigentümer: Supply-Chain-Umfang (ist vuln-scan für jedes Repo verpflichtend oder ein
Opt-in-Paket?); optionale Pakete (contracts, architecture) jetzt oder später;
Bündelung (ein v1.1.0, oder betterleaks + Doku zuerst). Zu beachten: feat-135 läuft auf
betterleaks v1 (MegaLinter 10.2.0 bündelt 1.7.3; sein Umzug zu v2, PR #10082, steht
aus), ein kurzer v1/v2-Aufspalter über die Estate ist also erwartet - beide sind
betterleaks.

REFERENZEN. feat-1-ci-gate-standard (D1-D14); LlmOps feat-135-offline-code-scanners;
SpecMgrDemo feat-5/6/7/8/9 (vuln-scan, license-check, sbom, verify-tools);
betterleaks-v2-Migrationsdokumentation. Diese Liste keimt die v1.1.0-Arbeit an (ein
künftiges feat-2 oder eine direkte Implementierung); hier ist noch nichts
implementiert. -->

- [x] Die offenen Entscheidungen mit dem Eigentümer vor den Supply-Chain-Punkten bestätigen: ob vuln-scan für jedes Repo verpflichtend oder ein Opt-in-Paket ist, ob die contracts- und architecture-Pakete jetzt ergänzt werden und ob alles in einem v1.1.0 gebündelt wird
- [x] GITLEAKS_IMAGE durch ein digest-gepinntes BETTERLEAKS_IMAGE (ghcr.io/betterleaks/betterleaks:v2.0.3, cosign-Signatur verifiziert) in tools/versions.env ersetzen
- [x] tools/gates/secret_scan.py auf den betterleaks-v2-Offline-Git-Scan aktualisieren (--redact, Exit 1 bei einem Befund, kein -v/--validate), den worktree-bewussten Mount und safe.directory beibehalten
- [x] Das CI-Tool-Versionen-TXT (7818b7e6) und die CI-Gate-Standard-SOP (5a8470d9) für den betterleaks Secret-Scan aktualisieren
- [x] Ein Seeded-Secret-Testfixture hinzufügen und bestätigen, dass secret-scan am Repository besteht und an der Fixture scheitert
- [ ] SBOM-Erzeugung zu den Sprachpaketen hinzufügen (java: cyclonedx-maven-plugin; js-ts und python: cdxgen)
- [ ] Ein vuln-scan-Gate hinzufügen, das OSV-Scanner über die SBOM mit einem Baseline-Level-Gate laufen lässt (das SpecMgrDemo-Modell)
- [ ] Ein optionales license-check-Gate hinzufügen, das SBOM-Lizenzen gegen eine Liste erlaubter Lizenzen vergleicht
- [x] Ein optionales verify-tools-Rezept hinzufügen, das prüft, ob die installierten Tool-Versionen tools/versions.env entsprechen
- [x] Ein CI-Gate-Katalog-TXT unter docs/ schreiben, das jedes Gate abdeckt: Zweck, Befehl, Exit-Codes (0/1/2), Befund-Interpretation und Fix, wie man ein Gate ergänzt, und den check-standard-Abweichungs- und Refresh-Flow
- [x] Einen "running the gates"-Quickstart und einen Gate-Katalog-Verweis zum README hinzufügen
- [x] v1.1.0 mit just release 1.1.0 veröffentlichen (Manifest-Bump, Tag, GitHub-Release-Asset, CHANGELOG, Marker)
- [x] Bestätigen, dass jedes Gate am Repository grün bleibt und die CI des Standards selbst besteht

## Kürzliche Aktualisierungen

<!-- Neuester Eintrag zuerst -- neue Einträge direkt unter diesem Kommentar einfügen. -->

### 2026-12-28T17:52:58.000Z - Abgeschlossen mit v1.1.0

Der v1.1.0-Umfang ist geliefert und veröffentlicht. betterleaks v2 hat gitleaks ersetzt
(Punkte 2-5), verify-tools ist gelandet (Punkt 9), die Gate-Dokumentation wurde in ihrer
überholten Form geschrieben - ein TXT pro Rezept plus der Katalog-SET (Punkte 10-11,
Entscheidungen D16/D17) - der Eigentümer hat die offenen Entscheidungen bestätigt (Punkt 1,
D15/D20), v1.1.0 ist veröffentlicht (Punkt 12: Tag v1.1.0 und das GitHub-Release mit dem
Manifest-Asset) und jedes Gate ist grün (Punkt 13: der komplette lokale Lauf am Release-Tip
plus die CI des Standards auf dev). Die Punkte 6-8 (SBOM, vuln-scan, license-check) sind
durch Entscheidung D20 auf v1.2.0 verschoben und in die v1.2.0-Aufgabenliste übernommen -
zusammen mit den Hardening-Befunden der Reviews. Das Feature, das diese Liste geliefert hat,
ist feat-4-v1-1-0-betterleaks-gate-documentation (fertig).

### 2026-12-27 16:27:03.390Z - Erstellt

Die v1.1.0-Aufgabenliste, übergeben an einen künftigen Agenten: den
feature-eingefrorenen gitleaks Secret-Scan durch betterleaks v2 ersetzen (Entscheidung
D15, vorgeschlagen), die Supply-Chain-Lücke bei Abhängigkeiten schliessen (SBOM,
vuln-scan, optionales license-check) und die Gates dokumentieren (ein Katalog-TXT + ein
README-Quickstart), dann v1.1.0 veröffentlichen. Die Empfehlungen sind als
vorgeschlagen eingebettet; der Supply-Chain-Umfang, die optionalen Pakete und die
Bündelung sind offen für den Eigentümer. Noch ist nichts implementiert - dies ist die
Übergabe.
