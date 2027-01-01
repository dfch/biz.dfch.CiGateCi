---
classification: null
created: '2026-12-28T18:54:39.626+01:00'
id: 56e9b389-be88-4dac-ae4e-a0cf642df626
status: done
type: tsk
updated: '2027-01-01T00:01:56.494+01:00'
version: 1.0.0
---

# CiGateCi v1.2.0 - gates supply chain et durcissement des gates

<!-- Contexte : le paquet de travail v1.2.0 pour le standard de gate CI, amorcé à la
clôture de feat-4 (2026-12-28). Il porte (a) les points supply chain reportés depuis le TSK
de passation v1.1.0 8c408671-d0ee-4db7-bc97-a407203ee2d0 (points 6-8) par la décision D20
de feat-4-v1-1-0-betterleaks-gate-documentation, (b) les constats de durcissement que les
trois reviews de feat-4 ont laissés ouverts comme non bloquants, (c) le suivi de
dfch/biz.dfch.SpecMgr issue #349 (l'orthographe ss dans la table de headings de), et (d)
l'extension des gates que le propriétaire a confirmée le 2026-12-28 (diagrams,
check-branch-flow, les gates de build/format/test par pack et les points optionnels de
tier 2). v1.1.0 est publié (tag v1.1.0, la release GitHub avec l'asset manifeste) ;
l'ensemble obligatoire des gates est inchangé. Le propriétaire confirme les décisions de
périmètre ouvertes avant les points supply chain. Le gate dead-code a rejoint le périmètre
le 2026-12-28 par décision du propriétaire : bloquant par défaut, outils par pack, SQL
reporté - les points dead-code ci-dessous portent les décisions. -->

- [x] Confirmer les décisions de périmètre ouvertes avec le propriétaire avant les points supply chain : le modèle opt-in de vuln-scan est décidé (D20) - confirmer le regroupement v1.2.0 et si les packs contracts et architecture viennent maintenant ou restent reportés (précédent D5)
- [x] Ajouter la génération SBOM aux packs de langue (java : cyclonedx-maven-plugin ; js-ts et python : cdxgen) - TSK 8c408671 point 6
- [x] Ajouter un gate vuln-scan exécutant OSV-Scanner sur le SBOM avec un gate de niveau baseline (le modèle SpecMgrDemo) - opt-in selon D20 ; l'ensemble obligatoire reste hors ligne et universel - TSK 8c408671 point 7
- [x] Ajouter un gate license-check optionnel comparant les licences SBOM à une liste de licences autorisées - TSK 8c408671 point 8
- [x] Ajouter le gate dead-code : une recette just et un job CI ; le script de gate tools/gates/dead_code.py détecte les langues du repository consommateur et exécute l'outil configuré par pack - python : vulture (le précédent SpecMgr), dotnet : roe dead-code, java : le ruleset PMD unusedcode, js-ts : knip, lua : luacheck ; SQL reporté - aucun outil viable
- [x] Rendre le gate dead-code bloquant par défaut (exit 1 sur un constat, pas de mode WARN) : un repository consommateur retire un constat uniquement par une configuration explicite - une whitelist/suppression par pack (packs/python/deadcode-whitelist, les points d'entrée et les globs ignore de roe.json, les ignores de knip.json, les suppressions PMD) ; les tests du gate suivent le motif test-gates (bons et mauvais exemples sous tests/)
- [x] Épingler les outils dead-code dans tools/versions.env (VULTURE_VERSION, ROE_VERSION, PMD_VERSION, KNIP_VERSION, LUACHECK_VERSION) et étendre check-pins ; chaque chemin d'installation suit les règles d'épinglage du standard (une version uvx épinglée, un manifeste dotnet tool épinglé, une version de paquet npm épinglée, une image conteneur épinglée par digest ou un téléchargement avec somme de contrôle)
- [x] Documenter le gate dead-code : le TXT de recette (en/de/fr), l'entrée du catalogue SET et les variantes TXT du README ; le modèle de suppression par pack et le report SQL vont dans la documentation de recette
- [x] Ajouter le gate diagrams : une recette just et un job CI ; le script de gate rend diagrams/**/*.puml hors ligne dans le conteneur PlantUML épinglé (digest PLANTUML_IMAGE dans tools/versions.env), compare le résultat aux SVG validés et échoue sur un SVG périmé ou orphelin ; un repository sans diagrammes sort 0 ; render-diagrams est le constructeur, pas un gate (le précédent GraphMgr et SpecVwr)
- [x] Ajouter le gate check-branch-flow : une recette just et un job CI pull_request_target ; une pull request vers main doit venir d'une branche release/* de ce repository ; il échoue en mode fermé (exit 2) sans le contexte d'événement ou GITHUB_TOKEN et passe pour les autres événements et pour un run local (le précédent GraphMgr)
- [x] Ajouter les gates de build, format et test par pack pour les packs dotnet, java et js-ts - le trio dotnet de GraphMgr comme modèle (format-dotnet : dotnet format --verify-no-changes après un restore verrouillé ; build : restore verrouillé, Release, avertissements en erreurs ; test-unit), avec la chaîne d'outils que chaque pack documente ; python reste sur lint-python et test-gates
- [x] Ajouter le gate coverage optionnel par pack (le modèle report-first de SpecMgrDemo : pas de seuil à l'adoption, le seuil fixé depuis la baseline mesurée ; JaCoCo pour java, Vitest v8 pour js-ts, coverage.py pour python, coverlet pour dotnet)
- [x] Ajouter les recettes de property tests optionnelles par pack (le modèle SpecMgrDemo : jqwik pour java, fast-check pour js-ts)
- [x] Ajouter le gate breaking-changes optionnel (oasdiff contre le contrat OpenAPI ; seulement pour un repository consommateur qui porte un contrat - le modèle SpecMgrDemo)
- [x] Ajouter les recettes de mutation tests optionnelles par pack (le modèle SpecMgrDemo : PIT pour java, Stryker pour js-ts ; cadence nocturne ou manuelle, pas un gate par pull request)
- [x] Intégrer la vérification NOTICE et d'attribution des licences dans la direction license-check (le modèle SpecMgr : la NOTICE liste les dépendances d'exécution directes ; pour les repositories de la famille AGPL)
- [x] Étendre commit-check avec les règles optionnelles de SpecVwr (l'identifiant de feature comme scope du commit ; pas de trailer Co-authored-by pour les assistants IA)
- [x] Garder la portée des annotations REUSE sur les fichiers qui ne peuvent pas porter un header : l'annotation packs/** se restreint aux README des packs quand un pack porte un script de gate (le script reçoit son propre header SPDX) ; la documentation de la recette reuse-lint consigne la règle - reuse lint reste la vérification de licence par fichier, la liste SPDX (reuse spdx) reste un artefact de release
- [x] Documenter les nouveaux gates : les TXT de recette (en/de/fr), les entrées du catalogue SET et les variantes TXT du README pour les gates diagrams et check-branch-flow, les gates de build/format/test par pack et les gates optionnels adoptés ; chaque nouveau script de gate suit le motif test-gates
- [x] Durcir make-readme : valider les trois sources avant de copier (la construction atomique ; amélioration I2 de la troisième review feat-4)
- [x] Ajouter les tests des branches de digest de verify-tools (le tag résout avec un digest correspondant, pas de RepoDigests, un digest différent ; les skips no-Docker et malformed-pin sont couverts - lacune de review)
- [x] Rendre le marqueur readme-source spécifique (un token se terminant par deux-points ou des métadonnées de source structurées) et signaler les chemins de fichiers fautifs en cas d'ambiguïté (code smell de review)
- [x] Traiter l'UTF-8 invalide dans tools/translation-languages.txt comme une configuration illisible (GateError, exit 2 - le parser attrape OSError mais pas UnicodeDecodeError ; lacune de review)
- [x] Restreindre la sonde de table de headings du gate drift à ValueError au lieu de toute Exception (une erreur interne de résolution ou de packaging ne doit pas se dégrader en skip informationnel - code smell de review)
- [x] Rejeter la langue source 'en' dans tools/translation-languages.txt (une variante EN obligatoire est nonsensée - amélioration de review)
- [ ] Optionnel : aligner la formulation de la Design Note make-readme du plan feat-4 avec le contrat d'implémentation (une source ambiguë sort aussi 1) - le plan feat-4 est historique ; n'intégrer la correction que si le plan est éditoré à nouveau
- [x] Après la livraison de l'orthographe ss par specmgr dans sa table de headings (dfch/biz.dfch.SpecMgr issue #349) et l'arrivée d'un bump de version specmgr : basculer vers ss les deux headings SOP allemands conservés avec sharp s (« Sicherheit und Vorsichtsmaßnahmen ») dans les traductions allemandes, et re-synchroniser la variante allemande
- [x] Publier v1.2.0 (just release 1.2.0)

## Mises à jour récentes

<!-- Entrée la plus récente d'abord -- insérer les nouvelles entrées directement sous ce commentaire. -->

### 2026-12-31T23:01:26.000Z - Re-synchronisation des headings de en ss terminée (specmgr 0.42.0)

specmgr 0.42.0 livre l'orthographe ss dans la table de headings de (dfch/biz.dfch.SpecMgr issue #349) ; il retire en même temps la clé avec sharp s, si bien que les deux headings SOP allemands ne se parsaient plus et ont été basculés directement dans les fichiers vers « Sicherheit und Vorsichtsmassnahmen » (specmgr ne peut pas éditer un document non parsable). Le pin SPECMGR_VERSION est passé de 0.40.0 à 0.42.0 (tools/versions.env, les TXT des versions d'outils et de verify-tools en en/de/fr, les deux commentaires de version vérifiée dans les scripts de gate, revérifiés sur 0.42.0). Les autres mots avec sharp s des documents allemands (gemäss, ausser, Mass, standardmässig, schliesst, ausserhalb) ont été basculés vers ss et README.de.md reconstruit. L'élément de re-synchronisation ss est coché en en/de/fr. Gates au vert : validate (156 contrôlés, 0 en échec), check-pins, check-translation-drift --strict et check-translation-coverage --strict (0 constat), check-readme, verify-tools (9 concordants), test-gates (477 réussis).

### 2026-12-29T21:29:38.979Z - Clôturé : v1.2.0 publié, fonctionnalité terminée

La release v1.2.0 a atterri : le commit de release 4d32bb4 (le manifeste standard_version 1.2.0, 42 fichiers ; tools/standard.env STANDARD_VERSION=1.2.0, l'épinglage f336385574059ecc6944d45c4b64b17cd1ba6ec7d946ff4fd5227b66a7c320a5), le tag v1.2.0 poussé, la GitHub release publiée (https://github.com/dfch/biz.dfch.CiGateCi/releases/tag/v1.2.0) avec l'asset standard-manifest.json ; le retitle du CHANGELOG est passé par la tâche 900.130 (c90b8ca). La fonctionnalité est terminée : feat-6-gate-improvement-1-2-0 statut done ; l'issue #6 se ferme avec elle (le précédent feat-4 : "issue #4 closes with this feature") ; PR #7 fusionnée (3435189). Le dernier élément (Release v1.2.0) est coché en en/de/fr (marqueur seul). Les deux éléments restants restent non cochés et sont documentés ici : l'élément Design-Note optionnel est hors périmètre (le plan feat-4 est historique - la liste hors périmètre du plan ; la correction n'est intégrée que si ce plan est modifié à nouveau), et le re-sync ss est conditionnel (tâche 900.120 : il a lieu dès que l'amont SpecMgr #349 + le bump specmgr atterrissent). La répétition du run de gates ACC-014 à l'arbre fini (la matrice locale complète des gates, chacune avec exit 0) : les neuf gates obligatoires (validate : 156 fichiers, linted=156 failed=0 ; commit-check : checked: 0, failed: 0 - la plage vide de dev sur origin/dev ; check-pins : failed: 0, les 26 clés requises ; check-sudo : 58 fichiers, failed: 0 ; check-workflows : actionlint exit 0 ; workflow-scan : aucun constat (1 ignoré, 35 supprimés) ; secret-scan : aucune fuite ; reuse-lint : conforme à REUSE 3.3 ; check-standard : standard 1.2.0, 42 fichiers, 0 drifted, 0 unlisted, 0 problèmes d'épinglage) et les 31 runs locaux du repository (lint-python : tous les checks passés ; test-gates : 477 passés, 0 failed, 0 skipped ; dead-code : PASS ; diagrams : passe sans rien à vérifier ; check-branch-flow : run local réussi ; sbom : PASS (1 pack : python) ; vuln-scan : PASS (0 constats, le scan réel) ; license-check : PASS (11 composants) ; coverage-python : PASS report-first, couverture de ligne 90.19 % ; coverage-java/coverage-js-ts/coverage-dotnet : passent sans rien à vérifier ; breaking-changes : PASS sans rien à vérifier (aucun contrat) ; property-test-java/property-test-js-ts/mutation-java/mutation-js-ts : passent sans rien à vérifier ; les neuf recettes trio format/build/test pour dotnet/java/js-ts : passent sans rien à vérifier ; check-translation-drift --strict : 51 documents EN, 2 langues, 102 paires, 0 constats ; check-translation-coverage --strict : 0 constats ; make-readme : les 3 READMEs construits ; check-readme : byte-identique ; verify-tools : 9 clés, 9 correspondances). Le statut du TSK est done.

### 2026-12-28T21:17:28.000Z - Périmètre d'extension des gates ajouté

Le propriétaire a confirmé (2026-12-28) : les gates de tier 1 (diagrams,
check-branch-flow, les gates de build/format/test par pack) et les gates optionnels de
tier 2 (coverage, property tests, breaking-changes, mutation, la vérification NOTICE, les
règles commit-check) rejoignent le périmètre v1.2.0. Ajout des onze points d'extension des
gates ; la question SPDX tranchée : reuse-lint impose déjà les informations de licence par
fichier, la portée des annotations REUSE reste sur les fichiers qui ne peuvent pas porter
un header, et la liste SPDX reste un artefact de release.

### 2026-12-28T21:07:03.000Z - Périmètre dead-code ajouté

Le propriétaire a confirmé le périmètre dead-code (2026-12-28) : le gate rejoint v1.2.0,
bloquant par défaut avec des whitelists explicites par pack, SQL reporté. Ajout des quatre
points dead-code - le gate avec ses outils par pack (python : vulture, dotnet : roe, java :
PMD unusedcode, js-ts : knip, lua : luacheck), la sémantique bloquant/whitelist avec les
tests test-gates, les épinglages versions.env avec check-pins et la documentation.

### 2026-12-28T17:52:58.000Z - Créé

La liste de tâches v1.2.0, amorcée à la clôture de feat-4 : les points supply chain reportés
depuis TSK 8c408671 (points 6-8) par la décision D20, les constats de durcissement que les
trois reviews de feat-4 ont laissés ouverts comme non bloquants, et le suivi de l'orthographe
ss dans de.json (dfch/biz.dfch.SpecMgr issue #349). Rien n'est encore implémenté - ceci est
la passation pour un agent futur.
