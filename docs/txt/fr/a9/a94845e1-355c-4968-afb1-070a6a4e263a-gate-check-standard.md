---
classification: null
created: '2026-12-27T20:44:13.315+01:00'
id: a94845e1-355c-4968-afb1-070a6a4e263a
status: draft
type: txt
updated: '2026-12-27T20:44:13.315+01:00'
version: 1.0.0
---

# Gate check-standard

Objet : les fichiers standard copiés correspondent au manifeste embarqué (feat-1,
REQ-006 ; le marqueur). biz.dfch.CiGateCi publie, par tag de release, un manifeste avec le
sha256 par fichier de chaque fichier qu'un adoptant copie. Un repository consommateur
embarque ce manifeste (tools/standard-manifest.json), épingle son sha256 dans
tools/standard.env et liste les déviations acceptées dans tools/standard-deviations.txt.
Ce gate vérifie les copies locales contre le manifeste embarqué, hors ligne (pas de
réseau, pas de jeton) : le sha256 du manifeste embarqué est égal à l'épinglage (sinon un
manifeste obsolète ou manipulé fait échouer) ; chaque fichier du manifeste est présent
avec un sha256 correspondant ; la dérive listée dans la baseline de déviations est
acceptée (met en garde) ; la dérive non listée fait échouer ; une entrée de baseline sans
dérive est un avertissement de déviation obsolète (la retirer). Le manifeste ne couvre que
les fichiers machine - la SOP est libre d'être copiée et modifiée par projet.

## Command

```text
just check-standard
```

La recette lance le script de gate `tools/gates/check_standard.py` avec `uv run --frozen python`.

## Parameters

Aucun via la recette. Le script accepte `--root DIR` (les tests de fixtures l'utilisent).

## Exit codes

- 0 : aucune dérive non listée (les déviations acceptées et les avertissements de
  déviation obsolète peuvent s'afficher).
- 1 : dérive non listée, fichier manquant, ou manifeste dont le sha256 diffère de
  l'épinglage.
- 2 : le gate ne peut pas décider - standard.env, le manifeste ou le fichier de déviations
  est manquant ou illisible.

## Findings and fix

Un fichier modifié ou manquant : le restaurer depuis la version de standard adoptée, ou
consigner la dérive acceptée dans tools/standard-deviations.txt (un chemin par ligne, ou
`path: reason`) quand la dérive est délibérée. Un épinglage de manifeste obsolète :
`just make-manifest --write` affiche le nouveau STANDARD_MANIFEST_SHA256 - le mettre dans
tools/standard.env (la recette release le fait au moment du tag). Une entrée de déviation
obsolète : la retirer de la baseline.

## CI job mapping

Le job CI `check-standard` exécute `just check-standard` ; l'identifiant du job est le nom
de la recette. Le job appartient à l'ensemble obligatoire de gates.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- SOP acf6bf2c-3863-4884-b951-fc65b509c10d: Adopting the CI Gate Standard

## Mises à jour

<!-- Entrée la plus récente d'abord -- insérer les nouvelles entrées directement sous ce commentaire. -->

### 2026-12-27 19:31:00.000+00:00 - Créé

La TXT de recette du gate `check-standard` (feat-4, REQ-002) : objet, commande, paramètres, codes de sortie, interprétation et correction des constats, correspondance de job CI.
