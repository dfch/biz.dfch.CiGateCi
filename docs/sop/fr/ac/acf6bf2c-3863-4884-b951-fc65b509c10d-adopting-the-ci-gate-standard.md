---
classification: null
created: '2026-12-27T20:42:06.278+01:00'
id: acf6bf2c-3863-4884-b951-fc65b509c10d
status: draft
type: sop
updated: '2026-12-29T10:45:11.719+01:00'
version: 1.1.0
---

# Adoption du standard de gate CI

## Objet

Cette SOP décrit comment un repository adopte le standard de gate CI : un nouveau
repository est généré à partir du modèle biz.dfch.CiGateCi, et un repository existant migre
vers le squelette. Le résultat est un repository dont la CI exécute l'ensemble obligatoire
de gates, chaque gate comme une recette `just`, chaque outil épinglé et le marqueur adopté.

## Périmètre

Cette SOP couvre les étapes d'adoption pour un nouveau repository et pour un repository
existant. Elle ne répète pas le standard lui-même (voir la SOP du standard de gate CI) ni
le fonctionnement interne des packs de langue.

## Définitions

- Squelette : le repository qui s'auto-vérifie que biz.dfch.CiGateCi fournit.
- Marqueur : le manifeste embarqué et `tools/standard.env` qui détectent la dérive.
- Pack : un pack de langue sous `packs/` (python, dotnet, java, js-ts, sql, lua, cpp).

## Rôles et responsabilités

### Approbateur

Le propriétaire du repository adoptant.

### Réalisateur

- Le mainteneur du repository adoptant, ou l'agent de codage agissant en son nom.

### Soutien

- biz.dfch.CiGateCi : le squelette, les scripts de gate, les packs et la table de versions.

### Consulté

- Aucun.

### Informé

- Aucun.

## Sûreté et précautions

- Exécuter chaque gate localement (`just <gate>`) jusqu'à ce qu'il soit vert avant
  d'ouvrir une pull request.
- Garder les commits d'une migration conventionnels ; le gate `commit-check` rejette le
  reste.
- Consigner toute dérive acceptée du marqueur dans `tools/standard-deviations.txt` plutôt
  que de modifier silencieusement un fichier de gate copié.

## Procédure

### Step 1: nouveau repository - générer à partir du modèle

Créer le repository à partir du modèle biz.dfch.CiGateCi (la fonctionnalité template-repo).
Le repository généré porte le squelette : le justfile, les scripts de gate, les fichiers de
marqueur et le workflow CI.

### Step 2: définir la langue

Ajouter les packs dont le repository a besoin (`packs/python`, `packs/dotnet`, `packs/java`, `packs/js-ts`, `packs/sql`), câbler leurs gates dans le justfile et
définir les versions de l'interpréteur et de la chaîne d'outils dans
`tools/versions.env`.

### Step 3: aligner les versions

Définir `tools/versions.env` sur l'ensemble recommandé de la TXT de la table de versions
- l'ensemble complet v1.2.0 : les 26 clés que `check-pins` exige (les neuf de l'ensemble
v1.1.0 plus les 17 épinglages v1.2.0 de feat-6, décisions D23-D26) - et exécuter
`just check-pins` jusqu'à ce qu'il passe.

### Step 4: repository existant - migrer

Copier le squelette (justfile, `tools/gates/`, les fichiers de marqueur, le workflow CI et
l'action de setup) dans le repository, adapter les chemins et la langue, et retirer les
anciens mécanismes de gate.

### Step 5: installer les hooks

Exécuter `pre-commit install` pour que le hook commit-msg (Conventional Commits) soit
actif. Les hooks n'appellent que les recettes just.

### Step 6: adopter le marqueur

Embarquer le manifeste de la version de standard adoptée, l'épingler dans
`tools/standard.env` et exécuter `just check-standard` jusqu'à ce qu'il passe.

### Step 7: rendre les gates checks obligatoires

Ajouter les jobs de gate comme checks obligatoires dans le jeu de règles de protection de
branche (une étape propriétaire sur la forge).

### Step 8: vérifier

Exécuter chaque gate localement jusqu'à ce qu'il soit vert, puis ouvrir une pull request ;
le run CI est la vérification (la tâche 120.140 de feat-1 est exactement cette étape).

## Artefacts liés

### Procédures opérationnelles standard

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard

## Informations complémentaires

Le squelette, les scripts de gate et les packs vivent dans biz.dfch.CiGateCi. Les versions
d'outils recommandées sont dans la TXT de la table de versions qui accompagne la SOP du
standard de gate CI.

## Mises à jour

### 2026-12-29 09:44:31.185+00:00 - L'ensemble de versions de la v1.2.0

Step 3 nomme l'ensemble complet v1.2.0 : la TXT de la table de versions et
`tools/versions.env` portent les 26 clés que `check-pins` exige (les neuf de l'ensemble
v1.1.0 plus les 17 épinglages v1.2.0 de feat-6, décisions D23-D26) ; le tour de
correction de la revue feat-6 (constat E1) a aligné la TXT sur le fichier, un adoptant
qui suit cette SOP passe `check-pins`.

### 2026-12-27 15:45:50.752+00:00 - Créé

La SOP de checklist d'adoption : comment un nouveau repository est généré à partir du
modèle et comment un repository existant migre vers le squelette qui s'auto-vérifie.
