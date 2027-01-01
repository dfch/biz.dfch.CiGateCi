---
classification: null
created: '2026-12-29T09:32:18.405+01:00'
id: 44f867f4-6eec-4a8f-9052-1d0c203ad150
status: draft
type: txt
updated: '2026-12-29T09:32:18.405+01:00'
version: 1.0.0
---

# Gate license-check

Objet : les licences des fichiers SBOM contre la liste des licences permises, avec la
vérification NOTICE et d'attribution des licences repliée dedans (feat-6-gate-improvement-1-2-0,
task 120.120 ; REQ-002 ; les modèles SpecMgrDemo et SpecMgr). Le gate est OPTIONNEL et opt-in
selon la décision D20 : le standard livre la recette, le script de gate et la documentation ;
un repository consommateur l'active dans son propre justfile et sa propre CI. Il lit les
fichiers SBOM build/sbom/*.cdx.json de `just sbom` (la recette a sbom comme prérequis) et
compare la licence de chaque composant (composants imbriqués compris) avec
tools/license/permitted-licenses.txt (une licence SPDX, ou une `licence WITH exception`, par
ligne) et la table des noms tools/license/license-names.txt (un nom libre => expression SPDX ;
la graine mappe les noms libres du patrimoine). La bibliothèque license-expression analyse
les expressions : OR est permis quand une alternative est permise, AND quand toutes les
parties sont permises, `X WITH Y` est une entrée whole. Le gate échoue fermé (fail closed) :
un composant sans licence, un nom libre que la table ne connaît pas, un LicenseRef ou un
DocumentRef, ou une expression que la bibliothèque ne peut pas analyser est NOT KNOWN et
arrête le gate ; une licence connue mais absente de la liste est NOT PERMITTED et arrête le
gate aussi. La vérification NOTICE (le modèle SpecMgr : la NOTICE liste les dépendances
d'exécution directes ; pour les repositories de la famille AGPL) : là où un fichier NOTICE
existe à la racine, il doit lister chaque dépendance d'exécution directe du SBOM (un
composant de premier niveau dont le scope est absent ou `required` ; la correspondance des
noms est insensible à la casse, `-`, `_` et `.` sont ignorés) ; un repository sans fichier
NOTICE saute la vérification.

## Command

```text
just license-check
```

La recette exécute le script de gate `tools/gates/license_check.py` avec `uv run --frozen
python`, après le prérequis `sbom`.

## Parameters

Aucun via la recette. Le script accepte `--root DIR` (les tests utilisent des arbres de
fixtures).

## Exit codes

Le contrat maison 0/1/2.

- 0 : toutes les licences sont permises et la vérification NOTICE est complète ou sautée.
- 1 : au moins une licence NOT PERMITTED ou NOT KNOWN, ou un trou NOTICE ; le gate nomme
  chaque composant et son statut.
- 2 : une erreur opérationnelle - un fichier manquant ou faux : le dossier SBOM, la liste
  des licences permises, la table des noms.

## Findings and fix

Chaque composant affiche OK ou STOP avec son statut. NOT PERMITTED : ajouter la licence à
tools/license/permitted-licenses.txt comme décision du propriétaire, ou remplacer la
dépendance. NOT KNOWN : ajouter le nom libre à tools/license/license-names.txt (`nom =>
expression SPDX`), ou corriger les métadonnées de licence à leur source. Un trou NOTICE :
ajouter la dépendance d'exécution directe à la NOTICE. Les deux listes sont de la
configuration par repository (les graines livrent avec le standard).

## CI job mapping

Le job CI `license-check` exécute `just license-check` avec un timeout de 20 minutes ;
l'identifiant du job est le nom de la recette. Le gate est optionnel selon D20 ; l'adoption
est par repository consommateur.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Mises à jour

<!-- Entrée la plus récente d'abord -- insérer les nouvelles entrées directement sous ce commentaire. -->

### 2026-12-29 08:29:54.927+00:00 - Créé

La TXT de recette du gate `license-check` (feat-6, REQ-002) : objet, commande, paramètres, codes de sortie, interprétation et correction des constats, correspondance de job CI.
