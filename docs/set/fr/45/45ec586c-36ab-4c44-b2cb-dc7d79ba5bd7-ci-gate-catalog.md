---
classification: null
created: '2026-12-27T20:42:36.259+01:00'
id: 45ec586c-36ab-4c44-b2cb-dc7d79ba5bd7
status: draft
type: set
updated: '2026-12-28T06:34:13.506+01:00'
version: 1.1.0
---

# Catalogue de gates CI

## Description

Le catalogue indexe chaque recette just publique de biz.dfch.CiGateCi (feat-4, REQ-002 et
REQ-003) : une TXT de recette par recette, listée dans les éléments ci-dessous dans
l'ordre du justfile. Chaque TXT de recette porte l'objet de la recette, sa commande
exacte telle qu'exécutée depuis la racine du repository, ses paramètres, ses codes de
sortie sous le contrat de gate (0 réussi, 1 constats, 2 ne peut pas décider, avec les
déviations par recette), l'interprétation de ses constats et la correction, et sa
correspondance de job CI. Chaque recette ajoutée plus tard reçoit aussi une TXT ici.

Les documents sur lesquels le catalogue s'appuie sont cités dans "Related documents"
ci-dessous (références typées) : la table de versions d'outils recommandée, le standard
lui-même et la checklist d'adoption.

### How to add a gate

Le modèle de la maison, suivant la SOP du standard de gate CI :

1. Le script de gate dans `tools/gates/`, suivant `_lib.py` : le contrat de codes de
   sortie partagé (0 réussi, 1 au moins un constat, 2 le gate ne peut pas décider),
   GateError pour le chemin ne-peut-pas-décider, et les aides run/uvx ; une couture
   `--root DIR` quand le gate est testable contre des arbres de fixtures.
2. La recette justfile : une recette par gate, le nom de la recette est le nom du gate ;
   les jobs CI exécutent exactement `just <recipe>` avec l'identifiant de job égal à la
   recette.
3. Le job CI dans `.github/workflows/ci.yml` : checkout avec persist-credentials false
   (fetch-depth 0 quand le gate lit l'historique), l'action de setup, une étape run.
4. Les tests avec de bonnes et de mauvaises fixtures sous `tests/` : chaque gate
   personnel passe sur bon et échoue sur mauvais (la recette test-gates le prouve).
5. La TXT de recette en en/de/fr sous `docs/txt/` (les éléments ci-dessous portent la
   TXT en ; les variantes partagent son id) et l'entrée catalogue ici.
6. La régénération du manifeste quand un fichier couvert par le manifeste a changé
   (`just make-manifest --write`, le sha256 imprimé dans `tools/standard.env`), pour que
   check-standard reste vert à la frontière de phase.

### The check-standard deviations and refresh flow

Le flux marqueur d'un repository consommateur (feat-1, REQ-006) : le manifeste embarqué
`tools/standard-manifest.json` est épinglé par sha256 dans `tools/standard.env`
(STANDARD_MANIFEST_SHA256) ; les déviations acceptées du manifeste embarqué sont listées
une par ligne dans `tools/standard-deviations.txt` - un fichier divergent listé là met en
garde au lieu d'échouer, et un fichier listé sans dérive est un avertissement de
déviation obsolète (le retirer). Pour rafraîchir après un changement de standard :
`just make-manifest --write` régénère le manifeste et imprime le nouveau
STANDARD_MANIFEST_SHA256 - à mettre dans `tools/standard.env` ; au moment du tag, la
recette `just release <version>` répète la régénération, épingle le manifeste, committe,
tape et crée la release GitHub avec le manifeste comme asset.

### Related documents

- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions
- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- SOP acf6bf2c-3863-4884-b951-fc65b509c10d: Adopting the CI Gate Standard

## Éléments

- TXT ac9a5292-77b4-4078-b414-d7527ca3072a: Recette default
- TXT 8d569ccd-0d92-4e1e-87f4-5857e51d357a: Gate validate
- TXT 65ba0fb9-4d13-48a8-befd-b160b7f69139: Gate commit-check
- TXT 7a2f8b1d-e22b-4a37-bb31-874d4ecb3157: Gate check-pins
- TXT 2eff1f9b-f17c-4195-904f-32a51edd9ba8: Gate check-sudo
- TXT 122b6622-e21e-43a9-ac42-2814912da75a: Gate check-workflows
- TXT e8a902ed-d76d-4f79-aa4a-5904e8ccbd3e: Gate workflow-scan
- TXT 156c507d-dc17-4b0c-aca4-f9bac9786d2b: Gate secret-scan
- TXT 9fdd05c8-1c77-45a6-84b4-18f1f4a41198: Gate reuse-lint
- TXT a94845e1-355c-4968-afb1-070a6a4e263a: Gate check-standard
- TXT 10c22903-2e00-4a76-858f-6311a6dd61f1: Gate check-translation-drift
- TXT b890f876-3b8c-4bb8-a4fd-4a1718f68f89: Gate check-translation-coverage
- TXT 1dd12723-58d7-48e3-85f7-769f0467b883: Recette verify-tools
- TXT 2bc46cec-a7b8-424e-acb2-5b143bbff76c: Gate check-readme
- TXT fa584463-c850-4c8f-98cb-20941c5730db: Recette lint-python
- TXT ccb455aa-1259-47c6-9bd0-533c6ca89126: Recette test-gates
- TXT 8d14531a-1802-42de-a6b3-f88d11bac171: Recette make-manifest
- TXT fea671ae-d6fe-4308-b01a-ee3470f8d060: Recette make-readme
- TXT 3d71192e-ee2c-413d-85d9-82e752af4df9: Recette release
