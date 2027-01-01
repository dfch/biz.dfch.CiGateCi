---
classification: null
created: '2026-12-27T20:44:32.706+01:00'
id: 3d71192e-ee2c-413d-85d9-82e752af4df9
status: draft
type: txt
updated: '2027-01-01T07:02:06.231+01:00'
version: 1.0.0
---

# Recette release-prepare

Objet : étape 1 sur 2 d'une release du standard, exécutée sur une branche `release/*` -
régénérer le manifeste avec la version consignée (`--version` et `--write`), épingler son
sha256 dans tools/standard.env, exécuter check-standard et commiter les deux fichiers de
marqueur (chore(release): vX). Elle ne crée ni tag ni release GitHub : les tags viennent
uniquement de `main`, donc l'étape 2 (`just release-publish`) s'exécute sur `main` après le
merge de la branche de release. Exécution propriétaire ; pas un gate.

## Command

```text
just release-prepare 1.2.1
```

## Parameters

`version` - l'argument positionnel obligatoire : la version de standard à préparer (le
sujet du commit est `chore(release): v<version>` ; le tag `v<version>` suit à l'étape 2).

## Exit codes

- 0 : le commit de release est sur la branche de release (manifeste et épinglage).
- 1 : une précondition n'est pas remplie - la branche courante n'est pas `release/*`,
  l'arbre de travail n'est pas propre, le tag `v<version>` existe déjà (en local ou sur
  origin), ou tools/standard.env consigne déjà la version (la release est préparée - pas
  de second commit de release).
- Non-zéro sinon : la recette s'arrête à la première étape en échec (set -euo pipefail) -
  un check-standard en échec ou une étape git en échec ; l'étape en échec se nomme
  elle-même dans la sortie.

## Findings and fix

Pas un gate - une étape en échec est une erreur opérationnelle, pas un constat : corriger
le problème nommé et relancer. Avant le run : vérifier le manifeste (`just make-manifest`
l'affiche sans écrire) et commiter tout le reste. Le déroulement de la release : créer
`release/x.y` depuis `dev`, exécuter cette recette, pousser la branche, ouvrir la pull
request vers `main` (check-branch-flow exige la tête `release/*`), la merger avec un commit
de merge, exécuter `just release-publish <version>` sur `main`, puis merger `main` dans
`dev`.

## CI job mapping

Aucun job CI - étape de release propriétaire/locale. La pull request vers `main` exécute
la CI complète sur le commit de release ; check-standard ne réussit qu'avec le manifeste
régénéré.

## Related documents

- TXT 3c45c0d3-a768-41a1-a46d-bb0f057379cc: Recipe release-publish
- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- SOP acf6bf2c-3863-4884-b951-fc65b509c10d: Adopting the CI Gate Standard

## Mises à jour

<!-- Entrée la plus récente d'abord -- insérer les nouvelles entrées directement sous ce commentaire. -->

### 2027-01-01 05:50:00.000+00:00 - Scindée en release-prepare et release-publish

Le propriétaire a décidé que les tags viennent uniquement de `main` : l'ancienne recette
`release` est scindée. Cette recette garde le manifeste, l'épinglage et le commit de
release sur la branche `release/*` ; `release-publish` tague et publie depuis `main` après
le merge.

### 2026-12-27 19:31:00.000+00:00 - Créé

La TXT de recette de `release` (feat-4, REQ-002) : objet, commande, paramètres, codes de sortie, interprétation et correction des constats, correspondance de job CI.
