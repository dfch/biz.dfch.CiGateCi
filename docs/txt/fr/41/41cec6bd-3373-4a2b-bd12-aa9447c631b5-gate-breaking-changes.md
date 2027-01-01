---
classification: null
created: '2026-12-29T09:32:52.693+01:00'
id: 41cec6bd-3373-4a2b-bd12-aa9447c631b5
status: draft
type: txt
updated: '2026-12-29T22:01:01.533+01:00'
version: 1.0.0
---

# Gate breaking-changes

Objet : les changements cassants du contrat OpenAPI, avec oasdiff (feat-6-gate-improvement-1-2-0,
task 150.120 ; REQ-008 ; le modèle SpecMgrDemo ; décision D26). Le gate ne tourne que s'il y a un
contrat dans un repository consommateur (par défaut contracts/openapi.yaml) : un repository
qui n'en porte pas réussit sans rien vérifier avec une ligne informative (ce repository n'en
porte aucun - le gate réussit ici sans rien vérifier, le motif dead-code "no language"). Il
compare le contrat avec la base de fusion de la branche cible (--base, sinon
$GITHUB_BASE_REF d'une pull request comme `origin/<ref>`, sinon origin/dev : une pull
request vers dev compare avec dev, une pull request de release vers main avec main - le
modèle justfile SpecMgrDemo) : ni la base ni HEAD n'ont le contrat -> le gate réussit sans
rien vérifier ; la base n'en a pas et HEAD en a un -> la pull request ajoute le contrat, le
gate réussit ; la base en a un et HEAD n'en a pas -> un contrat supprimé est un changement
cassant de toute l'interface, le gate arrête (code de sortie 1) ; les deux l'ont -> la
comparaison tourne.

La comparaison porte la politique SpecMgrDemo en intégralité (décision D26) : oasdiff est un
téléchargement à somme de contrôle (OASDIFF_VERSION/OASDIFF_SHA256 de tools/versions.env ;
Linux x86_64 seulement ; OASDIFF_BIN nomme un autre binaire et saute l'installation - la
couture de test). Le fichier de niveaux de sévérité (tools/breaking/oasdiff-severity-levels.txt)
fixe le niveau err pour les suppressions d'une propriété de réponse, d'une réponse et d'une
valeur d'enum d'une réponse. Le gate exécute `oasdiff breaking <base> <revision> --fail-on
ERR` dans un nouveau dossier vide sans les variables OASDIFF_* (un fichier de configuration de
repository ne peut pas désactiver la vérification). Pour chaque entrée du fichier d'ignores
(tools/breaking/breaking-changes-ignore.txt ; quatre éléments par ligne
`<METHOD> <path> <le changement> | <cause> | #<issue> | <release>`) il relance oasdiff avec
cette seule entrée ; les changements qui disparaissent sont ceux que l'entrée ignore (le gate
utilise le matching d'oasdiff, pas sa propre copie de la règle). Un changement de niveau error
que aucune entrée n'ignore arrête le gate (code de sortie 1). Si au moins une entrée est
utilisée, `info.version` de la révision doit être plus haute que celle de la base (la
précédence Semantic Versioning 2.0.0 ; base 0.x : le minor doit monter, base 1.x : le major
doit monter). Une entrée qui ne correspond à aucun changement est un AVERTISSEMENT (le
propriétaire la retire).

## Command

```text
just breaking-changes
```

La recette exécute le script de gate `tools/gates/breaking_changes.py` avec `uv run --frozen
python`.

## Parameters

`*args`, transmis au script : `--root DIR`, `--base REF` (la base de la comparaison),
`--contract PATH` (le chemin du contrat relatif au repository), `--ignore PATH` (le
fichier d'ignores), `--severity-levels PATH` (le fichier de niveaux de sévérité).

## Exit codes

Le contrat maison 0/1/2.

- 0 : réussi - pas de contrat (le gate réussit sans rien vérifier), la pull request ajoute
  le contrat, aucun changement cassant, ou chaque changement cassant est ignoré avec une
  montée de version (les entrées périmées avertissent).
- 1 : un arrêt - un changement cassant que aucune entrée n'ignore, une entrée utilisée avec une
  version qui ne monte pas, un fichier d'ignores incorrect, un contrat supprimé.
- 2 : le gate ne peut pas décider - une base qui n'existe pas ou n'a pas de base de fusion
  avec HEAD, un fichier ignore ou severity manquant, oasdiff qui ne peut pas lire un fichier ou
  dont les résultats divergent.

## Findings and fix

Le message d'arrêt nomme le changement et la ligne que le propriétaire peut ajouter au fichier
d'ignores (l'entrée à quatre éléments) ; un changement cassant accepté demande aussi que la
version du contrat (`info.version`) monte. Une entrée périmée (aucun changement ne lui
correspond) est un avertissement : retirer l'entrée de
tools/breaking/breaking-changes-ignore.txt.

## CI job mapping

Le job CI `breaking-changes` exécute `just breaking-changes` dans ci.yml avec fetch-depth:
0 (la base de fusion a besoin de l'historique, le précédent commit-check) et un timeout de 20
minutes (le premier run télécharge oasdiff à somme de contrôle) ; l'identifiant du job est le
nom de la recette. Le gate ne tourne que là où le repository porte un contrat.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Mises à jour

<!-- Entrée la plus récente d'abord -- insérer les nouvelles entrées directement sous ce commentaire. -->

### 2026-12-29 08:29:54.927+00:00 - Créé

La TXT de recette du gate `breaking-changes` (feat-6, REQ-008) : objet, commande, paramètres, codes de sortie, interprétation et correction des constats, correspondance de job CI.
