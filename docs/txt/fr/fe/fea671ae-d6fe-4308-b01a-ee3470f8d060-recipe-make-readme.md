---
classification: null
created: '2026-12-27T20:44:32.668+01:00'
id: fea671ae-d6fe-4308-b01a-ee3470f8d060
status: draft
type: txt
updated: '2026-12-27T20:44:32.668+01:00'
version: 1.0.0
---

# Recette make-readme

Objet : construire README.md, README.de.md et README.fr.md - copies complètes
byte-identiques (frontmatter, corps et Updates inclus ; aucune transformation, décision
D18) des variantes en/de/fr du TXT README (feat-4, REQ-004). Le TXT README d'une langue
est localisé par le jeton de marqueur stable de la convention dans son commentaire HTML
do-not-edit (le scan _lib.readme_sources) : exactement un fichier par langue peut le
porter, sous docs/txt/{en,de,fr}. C'est une étape de build, pas un gate ; le gate
check-readme contrôle le résultat en CI.

## Command

```text
just make-readme
```

La recette lance le script de build `tools/gates/make_readme.py` avec `uv run --frozen python`.

## Parameters

Aucun via la recette. Le script accepte `--root DIR` (les tests de fixtures l'utilisent).

## Exit codes

- 0 : chaque fichier de variante existe et a été copié.
- 1 : un TXT de variante est manquant ou ambigu (aucun fichier de marqueur, ou plus d'un -
  la source ne peut pas être résolue) ; le rapport nomme la langue.
- 2 : la recette elle-même échoue (un mauvais argument, une cible non inscriptible).

## Findings and fix

Pas un gate - un build en échec est une erreur opérationnelle : exit 1 signifie que le TXT
README de la langue nommée est manquant (le créer, portant le jeton de marqueur
exactement une fois) ou dupliqué (retirer le doublon) ; exit 2 signifie que le dossier
cible ou les arguments sont mauvais. Après un build réussi, exécuter `just check-readme`
pour confirmer que les copies correspondent byte pour byte.

## CI job mapping

Aucun job CI - étape de build propriétaire/locale. Les README sont des artefacts committés
; la CI les contrôle avec check-readme et ne les reconstruit jamais.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard

## Mises à jour

<!-- Entrée la plus récente d'abord -- insérer les nouvelles entrées directement sous ce commentaire. -->

### 2026-12-27 19:31:00.000+00:00 - Créé

La TXT de recette de `make-readme` (feat-4, REQ-002) : objet, commande, paramètres, codes de sortie, interprétation et correction des constats, correspondance de job CI.
