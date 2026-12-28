---
classification: null
created: '2026-12-27T20:42:24.491+01:00'
id: 8c408671-d0ee-4db7-bc97-a407203ee2d0
status: done
type: tsk
updated: '2026-12-28T18:55:04.082+01:00'
version: 1.0.0
---

# CiGateCi v1.1.0 - vérification des secrets betterleaks, gates de supply chain et documentation des gates

<!-- Contexte : un agent futur implémente cette liste ; le propriétaire confirme les
décisions ouvertes. Le standard a été livré en v1.0.0 (feat-1-ci-gate-standard, décisions
D1-D14).

POURQUOI BETTERLEAKS. gitleaks est figé en caractéristiques (seulement des correctifs de
sécurité depuis 2026-05-21, aucune nouvelle règle ; dernière v8.30.1). betterleaks v2.0.3
(stable 2026-12-16, MIT, par l'auteur de gitleaks, financé par Aikido) est son successeur :
un rappel plus élevé (98,6 % contre 70,4 % sur CredData ; 12/12 contre 10/12 dans un test
seedé), moins de faux positifs, plus rapide, et un container officiel signé cosign
ghcr.io/betterleaks/betterleaks:v2 - ce qui convient au modèle de container épinglé par
digest du standard. LlmOps feat-135-offline-code-scanners utilise déjà betterleaks via
MegaLinter v10.2.0. La vérification secret-scan de ce repo exécute gitleaks comme
container épinglé par digest, hors ligne (--network none), sans configuration
personnalisée, le basculement est donc peu coûteux ici ; SpecMgrDemo porte un
gitleaks.toml + baseline et nécessiterait une conversion de configuration (v2 abandonne
.gitleaks.toml ; allowlist devient prefilter/filter).

SUPPLY CHAIN. Le standard a secret-scan (secrets dans l'historique) et reuse-lint (en-têtes
de fichier) mais rien pour les vulnérabilités ou les licences des dépendances - la lacune
que SpecMgrDemo couvre (vuln-scan via OSV-Scanner, license-check, sbom). La CI a le réseau
pour api.osv.dev (contrairement à la pile hors ligne de feat-135, qui exclut délibérément
SCA).

DOCUMENTATION. Il n'y a pas de référence opérateur par gate ; la SOP énonce les règles du
standard, pas comment exécuter et interpréter chaque gate.

DÉCISIONS. D15 (proposée) : secret-scan bascule vers betterleaks v2, appelé directement
(un container épinglé par digest, pas via MegaLinter - le standard épingle chaque outil
directement), en mode de détection hors ligne (pas de -v/--validate, qui envoie des
identifiants aux fournisseurs), avec --redact et exit 1 sur un constat. OUVERT pour le
propriétaire : périmètre supply chain (vuln-scan est-il obligatoire pour chaque repo ou un
pack opt-in ?) ; packs optionnels (contracts, architecture) maintenant ou plus tard ;
regroupement (un seul v1.1.0, ou betterleaks + docs d'abord). Note : feat-135 est sur
betterleaks v1 (MegaLinter 10.2.0 embarque 1.7.3 ; sa migration vers v2, PR #10082, est en
attente), une brève scission v1/v2 à travers le parc est donc attendue - les deux sont
betterleaks.

RÉFÉRENCES. feat-1-ci-gate-standard (D1-D14) ; LlmOps feat-135-offline-code-scanners ;
SpecMgrDemo feat-5/6/7/8/9 (vuln-scan, license-check, sbom, verify-tools) ; documentation
de migration betterleaks v2. Cette liste amorce le travail v1.1.0 (un futur feat-2 ou une
implémentation directe) ; rien n'est encore implémenté ici. -->

- [x] Confirmer les décisions ouvertes avec le propriétaire avant les points supply chain : si vuln-scan est obligatoire pour chaque repo ou un pack opt-in, s'ajouter les packs contracts et architecture maintenant, et si tout est regroupé dans un seul v1.1.0
- [x] Remplacer GITLEAKS_IMAGE par un BETTERLEAKS_IMAGE épinglé par digest (ghcr.io/betterleaks/betterleaks:v2.0.3, signature cosign vérifiée) dans tools/versions.env
- [x] Mettre à jour tools/gates/secret_scan.py vers le scan git hors ligne de betterleaks v2 (--redact, exit 1 sur un constat, pas de -v/--validate), en conservant le montage sensible aux worktrees et safe.directory
- [x] Mettre à jour la TXT des versions d'outils CI (7818b7e6) et la SOP du standard de gate CI (5a8470d9) pour la vérification des secrets betterleaks
- [x] Ajouter une fixture de test à secret inséré et confirmer que secret-scan passe sur le repository et échoue sur la fixture
- [ ] Ajouter la génération SBOM aux packs de langue (java : cyclonedx-maven-plugin ; js-ts et python : cdxgen)
- [ ] Ajouter un gate vuln-scan exécutant OSV-Scanner sur le SBOM avec un gate de niveau baseline (le modèle SpecMgrDemo)
- [ ] Ajouter un gate license-check optionnel comparant les licences SBOM à une liste de licences autorisées
- [x] Ajouter une recette verify-tools optionnelle vérifiant que les versions d'outils installées sont égales à tools/versions.env
- [x] Écrire un TXT de catalogue de gates CI sous docs/ couvrant chaque gate : objet, commande, codes de sortie (0/1/2), interprétation et correction des constats, comment ajouter un gate, et le flux de déviations et de rafraîchissement de check-standard
- [x] Ajouter un quickstart "running the gates" et un pointeur vers le catalogue de gates au README
- [x] Publier v1.1.0 avec just release 1.1.0 (incrémentation du manifeste, tag, asset de release GitHub, CHANGELOG, marqueur)
- [x] Confirmer que chaque gate reste vert sur le repository et que la CI du standard elle-même passe

## Mises à jour récentes

<!-- Entrée la plus récente d'abord -- insérer les nouvelles entrées directement sous ce commentaire. -->

### 2026-12-28T17:52:58.000Z - Clôturé avec v1.1.0

Le périmètre v1.1.0 est livré et publié. betterleaks v2 a remplacé gitleaks (points 2-5),
verify-tools est arrivé (point 9), la documentation des gates a été écrite dans sa forme
supersédée - un TXT par recette plus le catalogue SET (points 10-11, décisions D16/D17) - le
propriétaire a confirmé les décisions ouvertes (point 1, D15/D20), v1.1.0 est publié (point
12 : tag v1.1.0 et la release GitHub avec l'asset manifeste) et chaque gate est vert (point
13 : la course locale complète au tip du release plus la CI du standard sur dev). Les points
6-8 (SBOM, vuln-scan, license-check) sont reportés à v1.2.0 par la décision D20 et repris
dans la liste de tâches v1.2.0 - avec les constats de durcissement des reviews. La feature
qui a livré cette liste est feat-4-v1-1-0-betterleaks-gate-documentation (terminée).

### 2026-12-27 16:27:03.390Z - Créé

La liste de tâches v1.1.0, transmise à un agent futur : remplacer la vérification des
secrets gitleaks figée en caractéristiques par betterleaks v2 (décision D15, proposée),
combler la lacune supply chain des dépendances (SBOM, vuln-scan, license-check optionnel)
et documenter les gates (un TXT catalogue + un quickstart README), puis publier v1.1.0. Les
recommandations sont intégrées en tant que proposées ; le périmètre supply chain, les packs
optionnels et le regroupement sont ouverts pour le propriétaire. Rien n'est encore
implémenté - ceci est la passation.
