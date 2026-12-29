---
classification: null
created: '2026-12-27T20:44:13.272+01:00'
id: 9fdd05c8-1c77-45a6-84b4-18f1f4a41198
status: draft
type: txt
updated: '2026-12-29T21:28:31.992+01:00'
version: 1.0.0
---

# Gate reuse-lint

Objet : le repository respecte la spécification REUSE 3.3 (feat-1, REQ-005) : chaque
fichier a son droit d'auteur et sa licence (MIT), dans un commentaire d'en-tête ou dans
une annotation de REUSE.toml, et chaque licence a son texte dans LICENSES/. L'outil est
reuse de REUSE_VERSION (tools/versions.env) avec uvx et l'extra charset-normalizer,
donc aucune libmagic n'est nécessaire. reuse ignore les fichiers que .gitignore ignore et
liste les fichiers des dossiers non suivis, donc un run local vérifie aussi les nouveaux
fichiers avant leur commit (et peut signaler une sortie de build dans un nouveau dossier
non suivi ; elle disparaît une fois le dossier suivi).

La portée des annotations reste sur les fichiers qui ne peuvent pas porter un en-tête
(feat-6, REQ-009) : reuse lint reste la vérification de licence par fichier, et la liste
SPDX (`reuse spdx`) reste un artefact de release - pas une entrée de gate. L'annotation
packs/** se restreint aux README des packs quand un pack porte un fichier qui porte son
propre en-tête SPDX : le fichier garde son propre en-tête SPDX (la condition plus large de
la décision D28, consignée explicitement dans D34 - le "script de gate" littéral de
REQ-009 est lu comme cette condition). La condition tient depuis que packs/python porte la
whitelist
dead-code packs/python/deadcode-whitelist/whitelist.py, qui porte son propre en-tête ;
l'annotation couvre packs/*/README.md.

## Command

```text
just reuse-lint
```

La recette lance le script de gate `tools/gates/reuse_lint.py` avec `uv run --frozen python`.

## Parameters

Aucun. La recette ne prend pas d'arguments et le script les rejette tous.

## Exit codes

- 0 : chaque fichier est conforme SPDX.
- 1 : au moins un fichier n'a pas son droit d'auteur ou sa licence ou les formate mal ;
  reuse nomme le fichier et le problème.
- 2 : le gate ne peut pas décider - le reuse épinglé ne peut pas tourner.

## Findings and fix

Ajouter l'en-tête SPDX (droit d'auteur et licence) au fichier nommé, ou l'annoter dans
REUSE.toml quand le fichier ne peut pas porter d'en-tête (un fichier généré - le motif des
variantes README générées), et garder LICENSES/MIT.txt. Relancer `just reuse-lint` jusqu'à
ce qu'il passe.

## CI job mapping

Le job CI `reuse-lint` exécute `just reuse-lint` ; l'identifiant du job est le nom de la
recette. Le job appartient à l'ensemble obligatoire de gates.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Mises à jour

<!-- Entrée la plus récente d'abord -- insérer les nouvelles entrées directement sous ce commentaire. -->

### 2026-12-29 11:27:12.469+00:00 - La condition de restriction énoncée telle qu'elle est

La documentation énonçait la condition de restriction de packs/** comme "quand un pack
porte un script de gate" et la justifiait avec whitelist.py - qui n'est pas un script de
gate (tour de correction de la doc feat-6, constat E1). La formulation s'aligne sur la
condition plus large que le plan consigne (les décisions D28, D34 : un fichier porté par
le pack qui porte son propre en-tête SPDX ; le "script de gate" littéral de REQ-009 est
lu comme cette condition). REUSE.toml porte la même formulation.

### 2026-12-29 08:34:00.000+00:00 - La règle de portée des annotations REUSE

La règle de restriction packs/** de REQ-009 consignée : l'annotation se restreint aux README
des packs quand un pack porte un script de gate et le script reçoit son propre en-tête SPDX ;
reuse lint reste la vérification de licence par fichier et la liste SPDX (reuse spdx) reste
un artefact de release (feat-6, task 170.120).

### 2026-12-27 19:31:00.000+00:00 - Créé

La TXT de recette du gate `reuse-lint` (feat-4, REQ-002) : objet, commande, paramètres, codes de sortie, interprétation et correction des constats, correspondance de job CI.
