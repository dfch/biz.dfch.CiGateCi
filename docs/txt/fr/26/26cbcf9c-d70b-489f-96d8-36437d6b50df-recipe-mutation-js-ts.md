---
classification: null
created: '2026-12-29T09:33:02.003+01:00'
id: 26cbcf9c-d70b-489f-96d8-36437d6b50df
status: draft
type: txt
updated: '2026-12-29T22:01:39.137+01:00'
version: 1.0.0
---

# Recipe mutation-js-ts

Objet : les tests de mutation du projet js-ts avec Stryker (feat-6-gate-improvement-1-2-0,
task 150.130 ; REQ-008 ; le modèle SpecMgrDemo, packs/js-ts/README.md). Une recette OPT-IN
avec une cadence NOCTURNE OU MANUELLE - PAS un gate par pull request (le plan fixe la cadence,
REQ-008 ; le standard livre la recette et un repository consommateur câble la cadence dans sa
propre CI - ce repository est python-only, la recette réussit ici sans rien vérifier). La recette
détecte le projet js-ts à la racine du repository (le marqueur de détection dead-code) :
package.json. Un repository sans le marqueur n'a pas de projet js-ts ; la recette réussit avec
une ligne informative (le motif dead-code "no language").

La toolchain du pack js-ts est pnpm (le pack la documente) : l'installation verrouillée
(`pnpm install --frozen-lockfile --ignore-scripts` ; le pnpm-lock.yaml est committé - le
"locked restore" du modèle GraphMgr). La recette vérifie d'abord que le paquet porte Stryker
(@stryker-mutator/core - l'outil du pack js-ts ; les versions sont celles du repository - le
pack js-ts épingle ses paquets npm dans package.json et pnpm-lock.yaml) et que le repository
câble le run de mutation dans stryker.config.json (la configuration porte le scope muté, le
runner de tests et les fichiers de rapport - le modèle SpecMgrDemo ; un épinglage d'outils
manquant est une erreur opérationnelle avec une indication, jamais une réussite silencieuse). Elle
exécute les tests de mutation : `pnpm exec stryker run` (la configuration produit le rapport
- le modèle SpecMgrDemo l'écrit dans mutation-report/ ; le repository consommateur garde le
dossier hors de git). Le score de mutation est une mesure de la suite de tests, pas un gate de
la pull request : un run vert réussit, un run rouge arrête (code de sortie 1).

## Command

```text
just mutation-js-ts
```

La recette exécute le script `tools/gates/mutation_js_ts.py` avec `uv run --frozen
python`.

## Parameters

Aucun via la recette. Le script accepte `--root DIR` (les tests utilisent des arbres de
fixtures et des repos scratch construits à l'exécution avec un faux pnpm - le motif de la
phase 140).

## Exit codes

Le contrat maison 0/1/2.

- 0 : le run Stryker est vert (ou le repository n'a pas de projet js-ts - la recette réussit
  sans rien vérifier avec une ligne informative).
- 1 : un constat - le run Stryker est rouge.
- 2 : une erreur opérationnelle - pnpm manque, pas de fichier de verrou, le câblage manque,
  une installation échouée.

## Findings and fix

Un mutant survivant : renforcer les tests (le rapport nomme le mutant et la source). Un run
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

### 2026-12-29 08:29:54.927+00:00 - Créé

La TXT de recette de la recette `mutation-js-ts` (feat-6, REQ-008) : objet, commande, paramètres, codes de sortie, interprétation et correction des constats, correspondance de job CI.
