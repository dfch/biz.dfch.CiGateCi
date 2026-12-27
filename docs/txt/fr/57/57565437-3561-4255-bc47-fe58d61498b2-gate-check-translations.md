---
classification: null
created: '2026-12-27T20:44:23.538+01:00'
id: 57565437-3561-4255-bc47-fe58d61498b2
status: draft
type: txt
updated: '2026-12-27T20:44:23.538+01:00'
version: 1.0.0
---

# Gate check-translations

Objet : les variantes de/fr de chaque document n'ont aucune dérive (feat-4, REQ-006 ;
décision D19). Le gate énumère les documents sous docs/*/en/ et leurs variantes de/fr
(pathspecs git, fichiers suivis et pas encore committés pêle-mêle), puis appelle l'outil
specmgr check_translation_drift pour chaque paire (type, id, language) - toutes les
paires dans un seul processus uvx, SPECMGR_VERSION lu depuis tools/versions.env à
l'exécution, jamais codé en dur. L'outil de dérive lève une erreur not-found quand un
côté est absent, donc l'énumération propre au gate signale les variantes manquantes et les
variantes orphelines (une variante sans source EN) comme des WARN de couverture sans
appeler l'outil pour elles. Les documents feat sont exclus : ils sont toujours anglais et
vivent sous .specmgr/, pas sous docs/.

## Command

```text
just check-translations
just check-translations --strict
```

La recette lance le script de gate `tools/gates/check_translations.py` avec `uv run --frozen python`.

## Parameters

`*args`, transmis au script : `--strict` (exit 1 sur n'importe quel constat au lieu de
warn) et `--root DIR` (les tests de fixtures dirigent l'énumération vers un arbre de
fixtures ; le gate définit SPECMGR_DOCS_DIR sur le dossier docs de la racine, pour que
toute la vérification suive la couture).

## Exit codes

- 0 : mode WARN terminé - avec ou sans lignes WARN (le défaut ; le job CI exécute la
  recette simple parce que check-workflows interdit les arguments dans les étapes run).
- 1 : --strict et au moins un constat (dérive structurelle, obsolescence ou lacune de
  couverture).
- 2 : un échec opérationnel - le specmgr épinglé ne peut pas tourner, ou versions.env est
  illisible.

## Findings and fix

Chaque constat est une ligne WARN nommant la paire de documents et le genre : dérive
structurelle (sections manquantes, supplémentaires, réordonnées ou non analysables),
obsolescence (le updated EN plus récent que celui de la variante), ou couverture (une
variante manquante, une variante orpheline). La correction : créer la variante manquante,
resynchroniser l'obsolète depuis la source EN mise à jour, retirer la variante orpheline -
puis relancer. `--strict` transforme les mêmes constats en échec bloquant une fois les
traductions complètes.

## CI job mapping

Le job CI `check-translations` exécute la recette simple `just check-translations` (aucun
argument) ; les lignes WARN sont visibles dans le log du job sans faire échouer le job
(décision D19).

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Mises à jour

<!-- Entrée la plus récente d'abord -- insérer les nouvelles entrées directement sous ce commentaire. -->

### 2026-12-27 19:31:00.000+00:00 - Créé

La TXT de recette du gate `check-translations` (feat-4, REQ-002) : objet, commande, paramètres, codes de sortie, interprétation et correction des constats, correspondance de job CI.
