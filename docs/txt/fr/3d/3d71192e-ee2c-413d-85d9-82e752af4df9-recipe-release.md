---
classification: null
created: '2026-12-27T20:44:32.706+01:00'
id: 3d71192e-ee2c-413d-85d9-82e752af4df9
status: draft
type: txt
updated: '2026-12-27T20:44:32.706+01:00'
version: 1.0.0
---

# Recette release

Objet : publier une version de standard - régénérer le manifeste avec la version consignée
(`--version` et `--write`), épingler son sha256 dans tools/standard.env, exécuter
check-standard, commiter les deux fichiers de marqueur (chore(release): vX), taguer vX et
créer la release GitHub avec le manifeste comme asset (gh release create). Exécution
propriétaire et dépendante du réseau (gh) ; pas un gate.

## Command

```text
just release 1.1.0
```

## Parameters

`version` - l'argument positionnel obligatoire : la version de standard à publier (le tag
et le titre de la release sont `v<version>`).

## Exit codes

- 0 : la version est publiée (manifeste, épinglage, commit, tag, asset de release).
- Non-zéro : la recette s'arrête à la première étape en échec (set -euo pipefail) - un
  check-standard en échec, un prérequis git ou gh manquant, ou un tag ou une release qui
  existe déjà ; l'étape en échec se nomme elle-même dans la sortie.

## Findings and fix

Pas un gate - une étape en échec est une erreur opérationnelle, pas un constat : corriger
le problème nommé (l'épinglage, le commit, l'authentification gh ou le réseau) et
relancer ; chaque étape régénère son artefact avant de l'écrire. Avant le run : vérifier
le manifeste (`just make-manifest` l'affiche sans écrire) et avoir l'arbre de travail
assez propre pour commiter les deux fichiers de marqueur.

## CI job mapping

Aucun job CI - étape de release propriétaire/locale. La CI tourne sur les pull requests et
les pushes vers les branches protégées ; elle ne crée jamais le tag ni la release.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- SOP acf6bf2c-3863-4884-b951-fc65b509c10d: Adopting the CI Gate Standard

## Mises à jour

<!-- Entrée la plus récente d'abord -- insérer les nouvelles entrées directement sous ce commentaire. -->

### 2026-12-27 19:31:00.000+00:00 - Créé

La TXT de recette de `release` (feat-4, REQ-002) : objet, commande, paramètres, codes de sortie, interprétation et correction des constats, correspondance de job CI.
