---
classification: null
created: '2027-01-01T06:59:21.824+01:00'
id: 3c45c0d3-a768-41a1-a46d-bb0f057379cc
status: draft
type: txt
updated: '2027-01-01T06:59:21.824+01:00'
version: 1.0.0
---

# Recette release-publish

Objet : étape 2 sur 2 d'une release du standard, exécutée sur `main` après le merge de la
pull request `release/*` - vérifier que `main` est propre et à origin/main, que
tools/standard.env consigne la version et que check-standard réussit, puis taguer vX,
pousser le tag et créer la release GitHub avec le manifeste comme asset
(gh release create --verify-tag). Les tags viennent uniquement de `main` : la recette
refuse de s'exécuter sur toute autre branche. Exécution propriétaire et dépendante du
réseau (git push, gh) ; pas un gate.

## Command

```text
just release-publish 1.2.1
```

## Parameters

`version` - l'argument positionnel obligatoire : la version de standard à publier (le tag
et le titre de la release sont `v<version>`) ; elle doit être égale à STANDARD_VERSION dans
tools/standard.env, que `just release-prepare <version>` a écrit sur la branche de
release.

## Exit codes

- 0 : la version est publiée (tag sur `main`, tag poussé, release GitHub avec l'asset du
  manifeste).
- 1 : une précondition n'est pas remplie - la branche courante n'est pas `main`, l'arbre de
  travail n'est pas propre, `main` n'est pas à origin/main, tools/standard.env consigne une
  autre version, ou le tag `v<version>` existe déjà (en local ou sur origin).
- Non-zéro sinon : la recette s'arrête à la première étape en échec (set -euo pipefail) -
  un check-standard en échec, le push du tag ou gh (authentification, réseau, une release
  existante) ; l'étape en échec se nomme elle-même dans la sortie.

## Findings and fix

Pas un gate - une étape en échec est une erreur opérationnelle, pas un constat : corriger
le problème nommé et relancer. Une STANDARD_VERSION différente signifie que le commit de
release manque sur `main` : exécuter `just release-prepare <version>` sur la branche de
release et merger d'abord sa pull request. Si le tag a été poussé mais que gh a échoué,
créer la release à la main pour le tag existant
(`gh release create v<version> tools/standard-manifest.json --verify-tag`). Après le run,
merger `main` dans `dev`.

## CI job mapping

Aucun job CI - étape de release propriétaire/locale. La CI tourne sur les pull requests et
les pushes vers les branches protégées ; elle ne crée jamais le tag ni la release.

## Related documents

- TXT 3d71192e-ee2c-413d-85d9-82e752af4df9: Recipe release-prepare
- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- SOP acf6bf2c-3863-4884-b951-fc65b509c10d: Adopting the CI Gate Standard

## Mises à jour

<!-- Entrée la plus récente d'abord -- insérer les nouvelles entrées directement sous ce commentaire. -->

### 2027-01-01 05:50:00.000+00:00 - Créé

La TXT de recette de `release-publish` : le propriétaire a décidé que les tags viennent
uniquement de `main`, donc l'ancienne recette `release` est scindée en release-prepare (la
branche de release) et release-publish (`main`).
