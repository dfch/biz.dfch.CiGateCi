---
classification: null
created: '2026-12-29T09:33:01.944+01:00'
id: 0fdf1d83-72af-4a35-a1a9-119f3cb46c95
status: draft
type: txt
updated: '2026-12-29T22:01:38.713+01:00'
version: 1.0.0
---

# Recipe mutation-java

Objet : les tests de mutation du projet java avec PIT (feat-6-gate-improvement-1-2-0, task
150.130 ; REQ-008 ; le modèle SpecMgrDemo, packs/java/README.md). Une recette OPT-IN avec une
cadence NOCTURNE OU MANUELLE - PAS un gate par pull request (le plan fixe la cadence, REQ-008 ;
le standard livre la recette et un repository consommateur câble la cadence dans sa propre CI
- ce repository ne porte pas de projet java, la recette réussit ici sans rien vérifier). La
recette détecte le projet java à la racine du repository (les marqueurs de détection
dead-code) : pom.xml -> l'ancrage Maven ; build.gradle ou build.gradle.kts -> un marqueur
Gradle. Un repository sans marqueur n'a pas de projet java ; la recette réussit avec une ligne
informative (le motif dead-code "no language").

La toolchain du pack java est le Maven Wrapper (`./mvnw` épingle Maven ; le pack le
documente) ; un marqueur Gradle sans pom.xml arrête la recette (code de sortie 2).

Un run de `./mvnw` démarre le goal PIT (PIT_VERSION de tools/versions.env, la règle
d'épinglage des plugins Maven du pack java - le motif CYCLONEDX_MAVEN_PLUGIN_VERSION ; le
modèle backend de mutation SpecMgrDemo) : la phase test-compile, puis
`org.pitest:pitest-maven:<version>:mutationCoverage`. PIT mute les classes compilées du
module et exécute les tests cibles du pom sur chaque mutant. Le run doit être vert : un run
rouge arrête la recette
(code de sortie 1). Il produit le rapport (le livrable) : target/pit-reports/ (index.html et
mutations.xml - les défauts de PIT ; le repository consommateur garde le dossier hors de git,
via target/) et affiche les nombres de mutations du rapport XML. Un projet sans racines de
source de tests est sauté par PIT : le run est vert sans rapport, et la recette affiche une
ligne informative (la cadence du rapport a besoin des tests du module ; packs/java/README.md
documente le câblage du pom).

## Command

```text
just mutation-java
```

La recette exécute le script `tools/gates/mutation_java.py` avec `uv run --frozen
python`.

## Parameters

Aucun via la recette. Le script accepte `--root DIR` (les tests utilisent des arbres de
fixtures et des repos scratch construits à l'exécution).

## Exit codes

Le contrat maison 0/1/2.

- 0 : le run PIT est vert (ou le repository n'a pas de projet java - la recette réussit
  sans rien vérifier avec une ligne informative). Un run vert sans rapport est une
  réussite, pas une erreur : un projet sans racines de sources de tests est ignoré par
  PIT, et la recette affiche une ligne informative (décision D31, correction de la revue
  E3 - la cadence du
  rapport nécessite les tests du module ; packs/java/README.md documente le câblage du pom).
- 1 : un constat - le run PIT est rouge (les tests cibles échouent sans mutation).
- 2 : une erreur opérationnelle - pas de Maven Wrapper, un repository uniquement Gradle, le
  run n'a pas pu s'exécuter (résolution de dépendances, une erreur d'exécution de plugin
  telle que le plugin de la bibliothèque de tests non câblé, une erreur du wrapper - la
  classification de la décision D31), le rapport PIT n'est pas lisible.

## Findings and fix

Un mutant survivant : renforcer les tests (le rapport nomme le mutant et le module). Un run
rouge : corriger l'erreur du run. Le score de mutation est une mesure de la suite de tests,
pas un gate de la pull request ; la cadence est nocturne ou manuelle.

## CI job mapping

AUCUN job CI propre - une recette opt-in sur une cadence nocturne ou manuelle, pas un gate
par pull request (le plan fixe la cadence, REQ-008 ; l'adoption est par repository
consommateur, qui câble la planification ou le run manuel dans sa propre CI).

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Mises à jour

<!-- Entrée la plus récente d'abord -- insérer les nouvelles entrées directement sous ce commentaire. -->

### 2026-12-29 09:44:31.185+00:00 - Le contrat de sortie du run vert sans rapport

Les sections de codes de sortie ont aligné la doc et le code (tour de correction de la
revue feat-6, constats E3/B1) : un run PIT vert sans rapport est une réussite avec une
ligne informative (un projet sans racines de sources de tests est ignoré par PIT - le
contrat implémenté, décision D31), et un échec opérationnel du run (résolution de
dépendances, une erreur d'exécution de plugin, une erreur du wrapper - la classification de
la décision D31) est le code 2, pas un constat.

### 2026-12-29 08:29:54.927+00:00 - Créé

La TXT de recette de la recette `mutation-java` (feat-6, REQ-008) : objet, commande, paramètres, codes de sortie, interprétation et correction des constats, correspondance de job CI.
