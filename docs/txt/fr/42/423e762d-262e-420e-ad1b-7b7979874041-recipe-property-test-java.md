---
classification: null
created: '2026-12-29T09:33:01.821+01:00'
id: 423e762d-262e-420e-ad1b-7b7979874041
status: draft
type: txt
updated: '2026-12-29T22:01:39.317+01:00'
version: 1.0.0
---

# Recipe property-test-java

Objet : les tests property du projet java avec jqwik (feat-6-gate-improvement-1-2-0, task
150.110 ; REQ-008 ; le modèle SpecMgrDemo, packs/java/README.md). Une recette OPT-IN, pas un
gate par pull request : le plan appelle les tests property des recettes ; un repository
consommateur qui les adopte les exécute sur la cadence qu'il choisit (le modèle de cadence
nocturne ou manuelle des recettes mutation). La recette détecte le projet java à la racine du
repository (les marqueurs de détection dead-code) : pom.xml -> l'ancrage Maven ; build.gradle
ou build.gradle.kts -> un marqueur Gradle. Un repository sans marqueur n'a pas de projet java ;
la recette réussit avec une ligne informative (le motif dead-code "no language") - ce
repository ne porte pas de projet java, la recette réussit ici sans rien vérifier.

La toolchain du pack java est le Maven Wrapper (`./mvnw` épingle Maven ; le pack le
documente) ; un marqueur Gradle sans pom.xml arrête la recette (code de sortie 2).

La recette vérifie d'abord que le pom porte jqwik (l'outil de tests property du pack java ; le
précédent roe-manifest : un épinglage d'outils manquant est une erreur opérationnelle avec
une indication, jamais une réussite silencieuse). Elle exécute les tests property : `./mvnw
--batch-mode --no-transfer-progress test -Dtest=*PropertyTest` (la convention SpecMgrDemo :
les classes de tests property portent le suffixe PropertyTest, et surefire exécute le motif
nommé ; le moteur jqwik de la JUnit Platform les exécute).

## Command

```text
just property-test-java
```

La recette exécute le script `tools/gates/property_test_java.py` avec `uv run --frozen
python`.

## Parameters

Aucun via la recette. Le script accepte `--root DIR` (les tests utilisent des arbres de
fixtures et des repos scratch construits à l'exécution).

## Exit codes

Le contrat maison 0/1/2.

- 0 : les tests property passent (ou le repository n'a pas de projet java - la recette réussit
  sans rien vérifier avec une ligne informative).
- 1 : un constat - un test property échoue ou le run ne trouve pas les tests property.
- 2 : une erreur opérationnelle - pas de Maven Wrapper, un repository uniquement Gradle,
  jqwik non câblé, le run n'a pas pu s'exécuter (résolution de dépendances, une erreur
  d'exécution de plugin, une erreur du wrapper - la classification de la décision D31).

## Findings and fix

Un test property en échec : corriger le code ou la property (l'échantillon falsifié nomme
l'entrée). Un run qui ne trouve pas de tests property : vérifier la convention de nommage
PropertyTest des classes. Un repository sans projet java réussit sans rien vérifier - la recette
est pour un repository consommateur qui en porte un.

## CI job mapping

AUCUN job CI propre - une recette opt-in sur une cadence nocturne ou manuelle, pas un gate
par pull request (le plan fixe la cadence, REQ-008 ; l'adoption est par repository
consommateur, qui câble la planification ou le run manuel dans sa propre CI).

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Mises à jour

<!-- Entrée la plus récente d'abord -- insérer les nouvelles entrées directement sous ce commentaire. -->

### 2026-12-29 09:44:31.185+00:00 - La classification du run Maven

Les sections de codes de sortie ont aligné la doc et le code (tour de correction de la
revue feat-6, constat B1) : un test property en échec ou un run sans tests property est un
constat (code 1) ; un échec opérationnel du run (résolution de dépendances, une erreur
d'exécution de plugin, une erreur du wrapper - la classification de la décision D31) est le
code 2.

### 2026-12-29 08:29:54.927+00:00 - Créé

La TXT de recette de la recette `property-test-java` (feat-6, REQ-008) : objet, commande, paramètres, codes de sortie, interprétation et correction des constats, correspondance de job CI.
