---
classification: null
created: '2026-12-27T20:44:13.109+01:00'
id: 122b6622-e21e-43a9-ac42-2814912da75a
status: draft
type: txt
updated: '2026-12-27T20:44:13.109+01:00'
version: 1.0.0
---

# Gate check-workflows

Objet : les workflows sont corrects et chaque job exécute un gate (feat-1,
REQ-001/REQ-005). Deux vérifications, les deux doivent passer : la forme de chaque
workflow (permissions exactement `contents: read` ; chaque job a des étapes et exactement
une étape `run:`, qui est exactement `just <job id>` avec l'identifiant du job une recette
du justfile ; un `name:` de job égal à son id ; une étape run ne porte que name/run/env et
aucune étape n'a `shell:` ; un workflow pull_request_target ne checkout jamais la tête de
la pull request et chaque checkout définit persist-credentials false), et actionlint avec
shellcheck dans le container ACTIONLINT_IMAGE épinglé de tools/versions.env, sans réseau,
avec le repository monté en lecture seule.

## Command

```text
just check-workflows
```

La recette lance le script de gate `tools/gates/check_workflows.py` avec `uv run --frozen python`.

## Parameters

Aucun via la recette. Le script accepte des fichiers de workflow optionnels et
`--justfile FILE` (les tests de fixtures les utilisent ; les fichiers donnés doivent être
dans le repository, ils sont montés dans le container).

## Exit codes

- 0 : les vérifications de forme et actionlint passent. Un repository sans fichiers de
  workflow passe avec le message "no workflows" - le chemin de fixture, pas un saut de ce
  repository.
- 1 : au moins une violation de forme ou un constat actionlint ; le rapport nomme le job,
  le fichier et la ligne.
- 2 : le gate ne peut pas décider - un workflow ne peut pas être analysé, ou le container
  ou l'outil épinglé est manquant.

## Findings and fix

Un constat de forme : ramener le YAML du workflow au contrat - une recette par job, la
référence de sécurité de l'étape 6 de la SOP. Un constat actionlint : corriger le workflow
ou l'action locale qu'il nomme. Ne pas ajouter d'accès réseau au container et ne pas
déplacer la logique de gate dans YAML.

## CI job mapping

Le job CI `check-workflows` exécute `just check-workflows` ; l'identifiant du job est le
nom de la recette. Le job appartient à l'ensemble obligatoire de gates.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Mises à jour

<!-- Entrée la plus récente d'abord -- insérer les nouvelles entrées directement sous ce commentaire. -->

### 2026-12-27 19:31:00.000+00:00 - Créé

La TXT de recette du gate `check-workflows` (feat-4, REQ-002) : objet, commande, paramètres, codes de sortie, interprétation et correction des constats, correspondance de job CI.
