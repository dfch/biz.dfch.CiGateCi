---
classification: null
created: '2026-12-27T20:44:13.228+01:00'
id: 156c507d-dc17-4b0c-aca4-f9bac9786d2b
status: draft
type: txt
updated: '2026-12-27T20:44:13.228+01:00'
version: 1.0.0
---

# Gate secret-scan

Objet : aucun secret (jeton, clé, mot de passe) dans un commit de l'historique git
(feat-1, REQ-005 ; feat-4, REQ-001). betterleaks v2 analyse chaque commit de
l'historique (`betterleaks git`) dans le container BETTERLEAKS_IMAGE épinglé de
tools/versions.env, sans réseau, en mode détection seulement : --redact affiche les
constats expurgés et --exit-code 1 se termine en non-zéro sur un constat ; -v/--validate
et -a/--analyze vérifieraient les identifiants contre les API des fournisseurs et ne sont
jamais utilisés. Ce repository n'exécute aucune configuration de scanner, donc les règles
par défaut intégrées s'appliquent. Le repository est monté en lecture seule ; dans un
worktree git, le dossier git commun est monté au même chemin, pour que tout l'historique
soit parcouru. La CI doit checkout tout l'historique (fetch-depth: 0) - un clone peu
profond cacherait des commits.

## Command

```text
just secret-scan
```

La recette lance le script de gate `tools/gates/secret_scan.py` avec `uv run --frozen python`.

## Parameters

Aucun via la recette. Le script accepte `--root DIR` (les tests construisent des repos
brouillons à l'exécution, hors de l'arbre de travail).

## Exit codes

- 0 : aucune fuite trouvée.
- 1 : betterleaks a trouvé au moins un secret dans l'historique ; la sortie est expurgée
  et nomme la règle, le chemin du fichier et le commit.
- 2 : le gate ne peut pas décider - Docker ou le container épinglé est manquant, ou le
  repository ne peut pas être lu.

## Findings and fix

Un constat nomme la règle, le chemin du fichier et le commit qui a introduit la
correspondance ; vérifier la correspondance à la main. Un vrai secret doit être tourné ET
retiré de l'historique - le constat vit dans le commit, donc un nouveau commit ne le
corrige pas : amender ou rebaser un commit local uniquement, ou filtrer l'historique pour
un commit poussé. Un littéral d'exemple ou de test qui n'est pas un vrai identifiant est
assemblé à partir de fragments concaténés pour que le scanner ne le détecte pas (le motif
de tests/test_secret_scan.py). Le gate n'est jamais fait taire en ajoutant une
configuration de scanner sans une décision du propriétaire.

## CI job mapping

Le job CI `secret-scan` exécute `just secret-scan` avec fetch-depth 0 et un timeout de
20 minutes ; l'identifiant du job est le nom de la recette. Le job appartient à
l'ensemble obligatoire de gates.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Mises à jour

<!-- Entrée la plus récente d'abord -- insérer les nouvelles entrées directement sous ce commentaire. -->

### 2026-12-27 19:31:00.000+00:00 - Créé

La TXT de recette du gate `secret-scan` (feat-4, REQ-002) : objet, commande, paramètres, codes de sortie, interprétation et correction des constats, correspondance de job CI.
