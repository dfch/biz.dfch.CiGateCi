---
classification: null
created: '2026-12-29T09:33:01.881+01:00'
id: b07735e9-422b-4521-a566-fd7e630e0438
status: draft
type: txt
updated: '2026-12-29T22:01:45.728+01:00'
version: 1.0.0
---

# Recipe property-test-js-ts

Objet : les tests property du projet js-ts avec fast-check (feat-6-gate-improvement-1-2-0,
task 150.110 ; REQ-008 ; le modèle SpecMgrDemo, packs/js-ts/README.md). Une recette OPT-IN,
pas un gate par pull request : le plan appelle les tests property des recettes ; un repository
consommateur qui les adopte les exécute sur la cadence qu'il choisit (le modèle de cadence
nocturne ou manuelle des recettes mutation). La recette détecte le projet js-ts à la racine du
repository (le marqueur de détection dead-code) : package.json. Un repository sans le marqueur
n'a pas de projet js-ts ; la recette réussit avec une ligne informative (le motif dead-code "no
language") - ce repository est python-only, la recette réussit ici sans rien vérifier.

La toolchain du pack js-ts est pnpm (le pack la documente) : l'installation verrouillée
(`pnpm install --frozen-lockfile --ignore-scripts` ; le pnpm-lock.yaml est committé - le
"locked restore" du modèle GraphMgr). La recette vérifie d'abord que le paquet porte fast-check
(l'outil de tests property du pack js-ts) et que le repository câble ses tests property dans
le script `test:property` (le précédent trio : le repository câble son propre câblage - comme
les scripts format:check et build ; un épinglage d'outils manquant est une erreur
opérationnelle avec une indication, jamais une réussite silencieuse). Elle exécute les tests
property : `pnpm run test:property` (le run Vitest des fichiers de tests property, avec
fast-check comme bibliothèque de properties - le modèle SpecMgrDemo exécute les tests property
via Vitest).

## Command

```text
just property-test-js-ts
```

La recette exécute le script `tools/gates/property_test_js_ts.py` avec `uv run --frozen
python`.

## Parameters

Aucun via la recette. Le script accepte `--root DIR` (les tests utilisent des arbres de
fixtures et des repos scratch construits à l'exécution avec un faux pnpm - le motif de la
phase 140).

## Exit codes

Le contrat maison 0/1/2.

- 0 : les tests property passent (ou le repository n'a pas de projet js-ts - la recette réussit
  sans rien vérifier avec une ligne informative).
- 1 : un constat - un test property échoue.
- 2 : une erreur opérationnelle - pnpm manque, pas de fichier de verrou, le câblage manque,
  une installation échouée.

## Findings and fix

Un test property en échec : corriger le code ou la property (l'échantillon falsifié nomme
l'entrée). Un repository sans projet js-ts réussit sans rien vérifier - la recette est pour un
repository consommateur qui en porte un.

## CI job mapping

AUCUN job CI propre - une recette opt-in sur une cadence nocturne ou manuelle, pas un gate
par pull request (le plan fixe la cadence, REQ-008 ; l'adoption est par repository
consommateur, qui câble la planification ou le run manuel dans sa propre CI).

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Mises à jour

<!-- Entrée la plus récente d'abord -- insérer les nouvelles entrées directement sous ce commentaire. -->

### 2026-12-29 08:29:54.927+00:00 - Créé

La TXT de recette de la recette `property-test-js-ts` (feat-6, REQ-008) : objet, commande, paramètres, codes de sortie, interprétation et correction des constats, correspondance de job CI.
