---
classification: null
created: '2026-12-29T09:32:52.505+01:00'
id: a77f9ca5-4608-4ba9-bbfe-2982196b0ab0
status: draft
type: txt
updated: '2026-12-29T22:01:45.668+01:00'
version: 1.0.0
---

# Gate coverage-java

Objet : le rapport de couverture du pack java avec JaCoCo, REPORT-FIRST (feat-6-gate-
improvement-1-2-0, task 150.100 ; REQ-008 ; le modèle report-first SpecMgrDemo,
packs/java/README.md). Le gate détecte le projet java à la racine du repository (les
marqueurs de détection dead-code) : pom.xml -> l'ancrage Maven ; build.gradle ou
build.gradle.kts -> un marqueur Gradle. Un repository sans marqueur n'a pas de projet java ;
le gate réussit avec une ligne informative (le motif dead-code "no language"). La toolchain du
pack java est le Maven Wrapper (`./mvnw` épingle Maven ; le pack le documente) ; un marqueur
Gradle sans pom.xml arrête le gate (code de sortie 2), comme le trio java.

Un run de `./mvnw` démarre les goals JaCoCo (JACOCO_VERSION de tools/versions.env, la règle
d'épinglage des plugins Maven du pack java - le motif CYCLONEDX_MAVEN_PLUGIN_VERSION ; le
modèle backend de couverture SpecMgrDemo) : prepare-agent, la phase test (les tests
unitaires du projet), report. Le run doit être vert : une suite rouge arrête le gate (code de
sortie 1). Il produit le rapport (le livrable) : target/site/jacoco/ (index.html et
jacoco.xml - le repository consommateur garde le dossier hors de git, via target/) et affiche
les nombres LINE et BRANCH de l'élément du rapport.

REPORT-FIRST (le plan, REQ-008) : pas de seuil à l'adoption. Un repository consommateur
fixe le seuil depuis sa base mesurée : une ligne `java <pourcent>` dans
tools/coverage/thresholds.txt ; avec un seuil, le gate échoue (code de sortie 1) quand la
couverture de lignes mesurée est en dessous. Sans ligne, le gate produit le rapport et
réussit.

## Command

```text
just coverage-java
```

La recette exécute le script de gate `tools/gates/coverage_java.py` avec `uv run --frozen
python`.

## Parameters

Aucun via la recette. Le script accepte `--root DIR` (les tests utilisent des arbres de
fixtures et des repos scratch construits à l'exécution).

## Exit codes

Le contrat maison 0/1/2.

- 0 : le rapport est produit (le run est vert ; le seuil est atteint ou aucun seuil n'est
  fixé - report-first à l'adoption).
- 1 : un constat - la suite est rouge (une erreur de compilation ou un test en échec) ou
  la couverture est sous le seuil configuré.
- 2 : une erreur opérationnelle - pas de Maven Wrapper, un repository uniquement Gradle, le
  run n'a pas pu s'exécuter (résolution de dépendances, une erreur d'exécution de l'agent
  JaCoCo ou d'un plugin, une erreur du wrapper - la classification de la décision D31), le
  rapport n'est pas produit, un fichier thresholds faux.

## Findings and fix

Un run rouge : corriger les tests en échec. Une couverture sous le seuil : augmenter la
couverture ou baisser la ligne de seuil dans tools/coverage/thresholds.txt (une décision du
propriétaire, fixée depuis la base mesurée). Sans ligne de seuil, le gate rapporte seulement.

## CI job mapping

Le job CI `coverage-java` exécute `just coverage-java` avec un timeout de 15 minutes ;
l'identifiant du job est le nom de la recette. Le job appartient à ci.yml ; il réussit
sans rien vérifier dans un repository sans projet java.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Mises à jour

<!-- Entrée la plus récente d'abord -- insérer les nouvelles entrées directement sous ce commentaire. -->

### 2026-12-29 09:44:31.185+00:00 - La classification du run Maven

Les sections de codes de sortie ont aligné la doc et le code (tour de correction de la
revue feat-6, constat B1) : une suite rouge (une erreur de compilation ou un test en échec)
est un constat (code 1) ; un échec opérationnel du run (résolution de dépendances, une
erreur d'exécution de l'agent JaCoCo ou d'un plugin, une erreur du wrapper - la
classification de la décision D31) est le code 2.

### 2026-12-29 08:29:54.927+00:00 - Créé

La TXT de recette du gate `coverage-java` (feat-6, REQ-008) : objet, commande, paramètres, codes de sortie, interprétation et correction des constats, correspondance de job CI.
