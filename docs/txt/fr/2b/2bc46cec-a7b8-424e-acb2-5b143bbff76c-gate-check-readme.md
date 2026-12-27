---
classification: null
created: '2026-12-27T20:44:23.680+01:00'
id: 2bc46cec-a7b8-424e-acb2-5b143bbff76c
status: draft
type: txt
updated: '2026-12-27T20:44:23.680+01:00'
version: 1.0.0
---

# Gate check-readme

Objet : les README générés correspondent octet par octet à leurs variantes TXT README
(feat-4, REQ-004 ; décision D18). Le contenu README vit dans un TXT SpecMgr par langue ;
le build make-readme copie chaque variante de manière byte-identique - frontmatter, corps
et Updates inclus, aucune transformation - vers README.md (en), README.de.md (de) et
README.fr.md (fr). Ce gate compare les octets de chaque copie avec sa source : un README
généré qui diffère de son TXT (ou est absent) casse la règle "le README est le document
moins rien" sur laquelle repose le build byte-identique. Le TXT README d'une langue est
localisé par le jeton de marqueur stable de la convention dans son commentaire HTML
do-not-edit (le scan _lib.readme_sources) : exactement un fichier par langue peut le
porter, sous docs/txt/{en,de,fr}.

## Command

```text
just check-readme
```

La recette lance le script de gate `tools/gates/check_readme.py` avec `uv run --frozen python`.

## Parameters

Aucun via la recette. Le script accepte `--root DIR` (les tests de fixtures l'utilisent).

## Exit codes

- 0 : les trois README correspondent byte-identiquement à leurs variantes.
- 1 : une différence ou une copie manquante ; le rapport nomme le fichier.
- 2 : un TXT source ne peut pas être lu - aucun fichier de marqueur ou plus d'un par langue
  (une source ambiguë ne peut pas être comparée), ou un fichier illisible.

## Findings and fix

Un README qui diffère : ne pas modifier la copie - modifier le TXT README et exécuter
`just make-readme` (le build est une copie complète byte-identique ; une copie modifiée à
la main est la violation que le gate existe pour attraper). Exit 2 : corriger le marqueur
source - exactement un fichier par langue porte le jeton de marqueur, et aucun autre
document ne le porte.

## CI job mapping

Le job CI `check-readme` exécute `just check-readme` ; l'identifiant du job est le nom de
la recette. Le job a été ajouté avec le mécanisme README (feat-4) ; l'ensemble
obligatoire de gates est inchangé.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard

## Mises à jour

<!-- Entrée la plus récente d'abord -- insérer les nouvelles entrées directement sous ce commentaire. -->

### 2026-12-27 19:31:00.000+00:00 - Créé

La TXT de recette du gate `check-readme` (feat-4, REQ-002) : objet, commande, paramètres, codes de sortie, interprétation et correction des constats, correspondance de job CI.
