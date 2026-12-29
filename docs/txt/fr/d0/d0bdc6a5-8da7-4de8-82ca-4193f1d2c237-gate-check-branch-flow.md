---
classification: null
created: '2026-12-29T09:32:28.853+01:00'
id: d0bdc6a5-8da7-4de8-82ca-4193f1d2c237
status: draft
type: txt
updated: '2026-12-29T21:27:53.818+01:00'
version: 1.0.0
---

# Gate check-branch-flow

Objet : une pull request vers `main` vient d'une branche `release/*` de ce repository
(feat-6-gate-improvement-1-2-0, task 140.110 ; REQ-006 ; le précédent GraphMgr). Le modèle de
branches : les branches de fonctionnalité sont mergées dans `dev` ; une branche de release
`release/x.y` est créée depuis `dev` et mergée dans `main` ; `main` ne reçoit que des
merges depuis `release/*` de ce repository. Les rulesets ne peuvent pas restreindre la
branche head d'une pull request, donc le gate le fait en required check. Sur un événement pull
request, le gate ne fait pas confiance au payload de l'événement stocké : il ne prend que le
numéro de la pull request et le repository depuis le payload ($GITHUB_EVENT_PATH) et lit
L'ÉTAT ACTUEL de la pull request depuis l'API REST (`GET
/repos/{owner}/{repo}/pulls/{number}`, avec $GITHUB_TOKEN à $GITHUB_API_URL), pour qu'un
re-run d'un ancien job vérifie la base d'aujourd'hui, pas celle de l'événement. Si la ref de
base est `main`, la ref head doit commencer par `release/` (et avoir un nom après), et le
repository head doit être le repository de base (une branche de fork nommée `release/x`
échoue, et un head sans repository - un fork supprimé - aussi). Les pull requests vers `dev`,
`release/*` ou une autre branche ne sont pas restreintes. Pour le type d'activité `edited`
avec une base changée, `changes.base.ref.from` est l'ancienne base et n'est qu'affiché.

## Command

```text
just check-branch-flow
just check-branch-flow --base REF --head REF
```

La recette exécute le script de gate `tools/gates/check_branch_flow.py` avec `uv run --frozen
python`.

## Parameters

`*args`, transmis au script : `--base REF --head REF` simule une pull request en local,
sans l'API et sans token (les deux sont requis ; ils priment sur l'événement) ; `--base-repo
OWNER/NAME` et `--head-repo OWNER/NAME` comparent les repositories comme pour un événement
(sans eux, le head simulé est dans le repository de base).

## Exit codes

Le contrat maison 0/1/2, fail closed.

- 0 : réussi - la pull request suit le modèle de branches, ou il n'y a pas de pull request à
  vérifier (un événement push, tout autre événement, un run local sans événement).
- 1 : un constat - la pull request ne suit pas le modèle de branches (un head non-release vers
  `main`, un head de fork, un head sans repository).
- 2 : le gate ne peut pas décider (fail closed) - un événement pull request ou push dont le
  payload est manquant ou illisible, un événement pull request sans numéro ou repository, pas
  de $GITHUB_TOKEN, une erreur réseau, une réponse autre que HTTP 200, une réponse sans les
  refs ; ou une erreur d'utilisation.

## Findings and fix

Le constat nomme les refs head et base de l'état actuel. Une pull request non-release vers
`main` : l'ouvrir depuis une branche `release/*` de ce repository (le modèle de branches),
ou la cibler vers une autre branche. Les modes fail-closed sont opérationnels : le job CI
fournit le contexte de l'événement et le token (pull_request_target avec pull-requests:read) ;
un run local réussit sans événement.

## CI job mapping

Le job CI `check-branch-flow` tourne dans le workflow branch-flow.yml (pull_request_target
avec les types d'activité opened, reopened, synchronize et edited ; les permissions au niveau
du job contents:read plus pull-requests:read ; le timeout de 15 minutes) - PAS dans ci.yml :
un déclencheur pull_request_target là ferait tourner tous les jobs de ci.yml, donc le
précédent GraphMgr isole le déclencheur sur ce job bon marché. L'identifiant du job est le nom
de la recette.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Mises à jour

<!-- Entrée la plus récente d'abord -- insérer les nouvelles entrées directement sous ce commentaire. -->

### 2026-12-29 08:29:54.927+00:00 - Créé

La TXT de recette du gate `check-branch-flow` (feat-6, REQ-006) : objet, commande, paramètres, codes de sortie, interprétation et correction des constats, correspondance de job CI.
