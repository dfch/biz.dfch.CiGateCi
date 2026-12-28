---
classification: null
created: '2026-12-28T06:34:00.061+01:00'
id: 10c22903-2e00-4a76-858f-6311a6dd61f1
status: draft
type: txt
updated: '2026-12-28T06:34:00.061+01:00'
version: 1.0.0
---

# Gate check-translation-drift

Objet : les variantes des documents n'ont ni dérive ni obsolescence (feat-4, REQ-006 ;
décisions D19, D21). Le gate découvre les langues de variantes sous docs/ dynamiquement -
les composants de chemin de langue en forme ISO-639-1, en exclue - énumère les documents
EN et les variantes de chaque langue découverte, puis appelle l'outil specmgr
check_translation_drift pour chaque paire complète (type, id, language) - toutes les
paires dans un seul processus uvx, SPECMGR_VERSION lu depuis tools/versions.env à
l'exécution, jamais codé en dur. Une paire avec un trou est ignorée silencieusement :
l'existence est le travail du gate de couverture (check-translation-coverage, REQ-009).
Une langue pour laquelle le specmgr épinglé n'a pas de table de titres est un saut
informatif : le gate sonde la table de titres avant l'appel de l'outil, affiche une ligne
INFO, et les paires de cette langue sont ignorées ; le saut ne compte jamais pour --strict.
Les documents feat sont exclus : ils sont toujours anglais et vivent sous .specmgr/, pas
sous docs/.

## Command

```text
just check-translation-drift
just check-translation-drift --strict
```

La recette lance le script de gate `tools/gates/check_translation_drift.py` avec `uv run --frozen python`.

## Parameters

`*args`, transmis au script : `--strict` (exit 1 sur n'importe quel constat au lieu de
warn) et `--root DIR` (les tests de fixtures dirigent l'énumération et l'outil de dérive
vers un arbre de fixtures ; le gate définit SPECMGR_DOCS_DIR sur le dossier docs de la
racine, pour que toute la vérification suive la couture).

## Exit codes

- 0 : mode WARN terminé - avec ou sans lignes WARN (le défaut ; le job CI exécute la
  recette simple parce que check-workflows interdit les arguments dans les étapes run).
- 1 : --strict et au moins un constat (dérive structurelle, obsolescence ou erreur de
  l'outil de dérive pour une paire).
- 2 : un échec opérationnel - le specmgr épinglé ne peut pas tourner, versions.env est
  illisible, ou aucun document EN n'existe sous docs/ (un gate qui ne vérifie rien ne
  protège rien).

## Findings and fix

Les lignes WARN nomment la paire de documents et le genre : dérive structurelle (sections
manquantes, supplémentaires, réordonnées ou non analysables), obsolescence (le updated EN
plus récent que celui de la variante), ou l'outil de dérive a levé une erreur sur la
paire. Les lignes INFO sont les sauts informatifs : une langue de variante pour laquelle
le specmgr épinglé n'a pas de table de titres - ses paires sont ignorées et le saut ne
compte jamais pour --strict. La correction : resynchroniser la variante dérivée ou
obsolète depuis la source EN mise à jour ; une langue non prise en charge a besoin de sa
table de titres dans specmgr (ou la langue quitte docs/). `--strict` transforme les
lignes WARN en échec bloquant.

## CI job mapping

Le job CI `check-translation-drift` exécute la recette simple
`just check-translation-drift` (aucun argument) ; les lignes WARN sont visibles dans le
log du job sans faire échouer le job (décision D19).

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Mises à jour

<!-- Entrée la plus récente d'abord -- insérer les nouvelles entrées directement sous ce commentaire. -->

### 2026-12-28 05:33:30.000+00:00 - Créé

La TXT de recette du gate `check-translation-drift` (feat-4, REQ-002 ; décision D21, la
scission du gate check-translations d'origine) : objet, commande, paramètres, codes de
sortie, interprétation et correction des constats, correspondance de job CI.
