---
classification: null
created: '2026-12-27T20:44:01.887+01:00'
id: 7a2f8b1d-e22b-4a37-bb31-874d4ecb3157
status: draft
type: txt
updated: '2026-12-27T20:44:01.887+01:00'
version: 1.0.0
---

# Gate check-pins

Objet : chaque épinglage est exact et égal à tools/versions.env, la source unique de
veérité des versions d'outils (feat-1, REQ-003/REQ-004). Les scripts de gate lisent
versions.env ; ce gate compare les fichiers qui ne peuvent pas le lire. Il signale un
constat pour une clé requise manquante, un `*_VERSION` imprécis ou un `*_IMAGE` malformé
dans versions.env ; une `.python-version` ou un `minimum_pre_commit_version` qui diffère
de l'épinglage ; un `uses:` de workflow ou d'action qui n'est pas une action locale, pas
un container épinglé par digest, ou pas un épinglage SHA de commit complet avec son
commentaire de version ; une entrée d'action de setup sans son entrée de version ou avec
une version erronée ; une entrée d'action locale dont la valeur par défaut n'est pas la
valeur épinglée ; un épinglage texte `tool==version` avec une autre version ; une image de
container dans tools/ ou le justfile sans `@sha256:`.

## Command

```text
just check-pins
```

La recette lance le script de gate `tools/gates/check_pins.py` avec `uv run --frozen python`.

## Parameters

Aucun via la recette. Le script accepte `--root DIR` (les tests de fixtures l'utilisent).

## Exit codes

- 0 : chaque épinglage est exact et égal à tools/versions.env.
- 1 : au moins un épinglage diffère, est manquant ou est imprécis ; chaque constat nomme
  le fichier, la ligne, la valeur attendue et la valeur réelle.
- 2 : le gate ne peut pas décider - tools/versions.env est manquant ou illisible, ou un
  fichier vérifié ne peut pas être lu.

## Findings and fix

Corriger l'épinglage répété pour qu'il soit égal à tools/versions.env - et quand la
version elle-même change, changer versions.env et chaque endroit que check-pins compare
dans le même commit - puis relancer `just check-pins`. Une version imprécise (1.2 au lieu
de 1.2.3) ou une référence de container sans digest est une violation d'épinglage même
quand la version est correcte.

## CI job mapping

Le job CI `check-pins` exécute `just check-pins` ; l'identifiant du job est le nom de la
recette. Le job appartient à l'ensemble obligatoire de gates.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Mises à jour

<!-- Entrée la plus récente d'abord -- insérer les nouvelles entrées directement sous ce commentaire. -->

### 2026-12-27 19:31:00.000+00:00 - Créé

La TXT de recette du gate `check-pins` (feat-4, REQ-002) : objet, commande, paramètres, codes de sortie, interprétation et correction des constats, correspondance de job CI.
