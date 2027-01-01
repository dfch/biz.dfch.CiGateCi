---
classification: null
created: '2026-12-28T06:34:08.453+01:00'
id: b890f876-3b8c-4bb8-a4fd-4a1718f68f89
status: draft
type: txt
updated: '2026-12-29T22:01:59.892+01:00'
version: 1.0.0
---

# Gate check-translation-coverage

Objet : chaque document EN a une variante dans chaque langue obligatoire, et aucune
variante orpheline n'existe (feat-4, REQ-009 ; décisions D19, D21). L'ensemble obligatoire
est la configuration du repository tools/translation-languages.txt - un code ISO par ligne,
la configuration du repository, non couverte par le manifeste, le même statut que
versions.env. Le gate énumère les documents EN et les variantes de chaque langue découverte
sous docs/ (énumération git pure, aucune dépendance specmgr, aucun processus d'outil
d'aucune sorte) et signale quand un document EN manque d'une variante dans une langue
obligatoire, et quand une variante orpheline - une variante dont le (type, id) n'a pas de
source EN - existe dans une langue quelconque.

## Command

```text
just check-translation-coverage
just check-translation-coverage --strict
```

La recette lance le script de gate `tools/gates/check_translation_coverage.py` avec
`uv run --frozen python`.

## Parameters

`*args`, transmis au script : `--strict` (exit 1 sur n'importe quel constat au lieu de
warn) et `--root DIR` (les tests de fixtures dirigent l'énumération vers un arbre de
fixtures ; la configuration et les documents sont lus depuis cette racine).

## Exit codes

- 0 : mode WARN terminé - avec ou sans lignes WARN (le défaut ; le job CI exécute la
  recette simple parce que check-workflows interdit les arguments dans les étapes run).
- 1 : --strict et au moins un constat (une variante obligatoire manquante, une variante
  orpheline, un document en double).
- 2 : un échec opérationnel - la configuration est absente ou illisible, une ligne de
  configuration a une forme incorrecte, ou aucun document EN n'existe sous docs/ (un gate
  qui ne vérifie rien ne protège rien).

## Findings and fix

Les lignes WARN nomment le document et le genre : une variante obligatoire manquante (un
document EN sans sa variante dans l'une des langues obligatoires), une variante orpheline
(une variante dont le (type, id) n'a pas de source EN, dans une langue quelconque -
l'énumération couvre toutes les langues), ou un document en double (le premier gagne). La
correction : créer la variante manquante via le MCP specmgr, la resynchroniser quand la
source EN change, retirer la variante orpheline - puis relancer. `--strict` transforme les
lignes WARN en échec bloquant.

## CI job mapping

Le job CI `check-translation-coverage` exécute la recette simple
`just check-translation-coverage` (aucun argument) ; les lignes WARN sont visibles dans le
log du job sans faire échouer le job (décision D19).

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Mises à jour

<!-- Entrée la plus récente d'abord -- insérer les nouvelles entrées directement sous ce commentaire. -->

### 2026-12-28 05:33:30.000+00:00 - Créé

La TXT de recette du gate `check-translation-coverage` (feat-4, REQ-002 ; décision D21,
la scission du gate check-translations d'origine) : objet, commande, paramètres, codes de
sortie, interprétation et correction des constats, correspondance de job CI.
