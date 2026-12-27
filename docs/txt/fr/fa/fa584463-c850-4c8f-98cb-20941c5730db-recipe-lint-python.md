---
classification: null
created: '2026-12-27T20:44:23.719+01:00'
id: fa584463-c850-4c8f-98cb-20941c5730db
status: draft
type: txt
updated: '2026-12-27T20:44:23.719+01:00'
version: 1.0.0
---

# Recette lint-python

Objet : les fichiers Python passent ruff - la vérification de format
(`ruff format --check .`) et le linter (`ruff check .`), tous les deux sur
l'environnement verrouillé (`uv run --frozen`). C'est une étape de lint du repository,
pas un script de gate : la recette exécute les outils directement.

## Command

```text
just lint-python
```

## Parameters

Aucun.

## Exit codes

- 0 : format et check propres.
- 1 : ruff signale au moins une différence de format ou un constat de lint (le code de
  sortie propre de ruff).
- Non-zéro aussi quand la chaîne d'outils épinglée ne peut pas démarrer (un échec
  opérationnel de uv/ruff).

## Findings and fix

La sortie nomme le fichier et la règle : exécuter `uv run --frozen ruff format .` pour
appliquer le formatage que le formateur veut, et corriger les constats du check (ou les
supprimer avec un noqa documenté quand la règle ne convient pas) ; relancer
`just lint-python` jusqu'à ce qu'il soit vert.

## CI job mapping

Le job CI `lint-python` exécute `just lint-python` après l'action de setup ;
l'identifiant du job est le nom de la recette.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Mises à jour

<!-- Entrée la plus récente d'abord -- insérer les nouvelles entrées directement sous ce commentaire. -->

### 2026-12-27 19:31:00.000+00:00 - Créé

La TXT de recette de `lint-python` (feat-4, REQ-002) : objet, commande, paramètres, codes de sortie, interprétation et correction des constats, correspondance de job CI.
