---
classification: null
created: '2026-12-27T20:44:01.943+01:00'
id: 2eff1f9b-f17c-4195-904f-32a51edd9ba8
status: draft
type: txt
updated: '2026-12-27T20:44:01.943+01:00'
version: 1.0.0
---

# Gate check-sudo

Objet : aucun script du projet n'exécute de commande avec sudo (feat-1, REQ-005) - un gate
ou une recette doit fonctionner avec les droits de l'utilisateur, localement et en CI.
Sans arguments, le gate vérifie les fichiers suivis et non ignorés par git de tools/,
.github/, .specmgr/feat/*/bin/ et le justfile ; les dossiers de fixtures (ils utilisent
sudo exprès) et le gate lui-même (il nomme la commande) sont exclus. Un constat est le mot
sudo au début d'une commande, sur une ligne qui n'est pas une ligne de commentaire.

## Command

```text
just check-sudo
```

La recette lance le script de gate `tools/gates/check_sudo.py` avec `uv run --frozen python`.

## Parameters

Aucun via la recette. Avec des arguments, le script ne vérifie que les fichiers donnés
(les tests l'utilisent).

## Exit codes

- 0 : aucun appel sudo trouvé.
- 1 : au moins une ligne exécute une commande avec sudo ; le constat nomme le fichier et
  la ligne.
- 2 : le gate ne peut pas décider - un fichier vérifié ne peut pas être lu.

## Findings and fix

Retirer le sudo de la ligne nommée : exécuter la commande avec les droits de l'utilisateur,
ce qui est la règle que le gate impose. Une correspondance dans un commentaire ou dans les
fixtures n'est pas un constat ; un constat sur un script actif est une erreur de
conception, pas un candidat à la suppression.

## CI job mapping

Le job CI `check-sudo` exécute `just check-sudo` ; l'identifiant du job est le nom de la
recette. Le job appartient à l'ensemble obligatoire de gates.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard

## Mises à jour

<!-- Entrée la plus récente d'abord -- insérer les nouvelles entrées directement sous ce commentaire. -->

### 2026-12-27 19:31:00.000+00:00 - Créé

La TXT de recette du gate `check-sudo` (feat-4, REQ-002) : objet, commande, paramètres, codes de sortie, interprétation et correction des constats, correspondance de job CI.
