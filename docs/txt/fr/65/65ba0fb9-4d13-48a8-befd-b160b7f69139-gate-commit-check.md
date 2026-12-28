---
classification: null
created: '2026-12-27T20:44:01.823+01:00'
id: 65ba0fb9-4d13-48a8-befd-b160b7f69139
status: draft
type: txt
updated: '2026-12-27T20:44:01.823+01:00'
version: 1.0.0
---

# Gate commit-check

Objet : les messages de commit d'une plage suivent Conventional Commits (feat-1,
REQ-005/REQ-009). La règle a une source : le hook pygrep `conventional-commit` dans
`.pre-commit-config.yaml` ; le gate lit sa regex d'entrée et ses arguments et les applique
comme pre-commit le fait (--multiline, --negate), pour que le hook et le gate ne dérivent
pas. Les commits de fusion sont ignorés, les commits déjà sur une branche protégée
(origin/dev, origin/main, origin/release/*) sont ignorés, et un run de push exclut chaque
ref protégé sauf celui qui est poussé.

## Command

```text
just commit-check
just commit-check origin/dev..HEAD
```

La recette lance le script de gate `tools/gates/commit_check.py` avec `uv run --frozen python`.

## Parameters

`*args` : une plage de commits optionnelle (`<base>..<head>`, par ex. `origin/dev..HEAD`).
Sans argument, la plage vient de la charge utile de l'événement GitHub en CI
(pull_request : base..head ; push : before..after, ou after seul pour une nouvelle
branche), sinon `origin/dev..HEAD`.

## Exit codes

- 0 : chaque message vérifié correspond à la regex du hook.
- 1 : au moins un message viole Conventional Commits ; le rapport nomme le commit.
- 2 : le gate ne peut pas décider - un argument inconnu, une charge utile d'événement
  manquante ou illisible, ou un commit base/head absent du clone (fail closed).

## Findings and fix

Le constat nomme le commit fautif et son message : réécrire le message dans la forme que
définit la regex du hook (git rebase, ou git commit --amend pour la pointe) et relancer.
Un constat sur la plage (un commit inconnu) pointe vers la profondeur de checkout : le job
CI checkout avec fetch-depth 0.

## CI job mapping

Le job CI `commit-check` exécute `just commit-check` avec fetch-depth 0 et
persist-credentials false ; l'identifiant du job est le nom de la recette. Le job
appartient à l'ensemble obligatoire de gates.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard

## Mises à jour

<!-- Entrée la plus récente d'abord -- insérer les nouvelles entrées directement sous ce commentaire. -->

### 2026-12-27 19:31:00.000+00:00 - Créé

La TXT de recette du gate `commit-check` (feat-4, REQ-002) : objet, commande, paramètres, codes de sortie, interprétation et correction des constats, correspondance de job CI.
