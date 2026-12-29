---
classification: null
created: '2026-12-29T09:32:52.429+01:00'
id: 93db0157-8a50-4091-aa46-53e11e9e4b16
status: draft
type: txt
updated: '2026-12-29T22:01:01.640+01:00'
version: 1.0.0
---

# Gate coverage-python

Objet : le rapport de couverture du pack python, REPORT-FIRST (feat-6-gate-improvement-1-2-0,
task 150.100 ; REQ-008 ; le modèle report-first SpecMgrDemo, packs/python/README.md). Le gate
détecte le projet python à la racine du repository (les marqueurs de détection dead-code) :
pyproject.toml ou uv.lock. Un repository sans marqueur n'a pas de projet python ; le gate
réussit avec une ligne informative (le motif dead-code "no language"). Il exécute la suite
pytest du repository sous coverage.py (COVERAGE_VERSION de tools/versions.env, la version
épinglée : le gate exécute `uv run --frozen --with coverage==<version>` dans l'environnement
du projet - une version d'outil épinglée exécutée par uv, PAS uvx (le motif vulture épingle
un appel uvx) - pour que le pytest verrouillé propre au repository tourne dessous).
La suite doit être verte : une suite rouge arrête le gate (code de sortie 1). Il produit le
rapport (le livrable) : build/coverage/coverage.json (les nombres que le seuil lit),
build/coverage/html/ (le rapport HTML) et les nombres du terminal sur la console.

REPORT-FIRST (le plan, REQ-008) : pas de seuil à l'adoption. Un repository consommateur
fixe le seuil depuis sa base mesurée : une ligne `python <pourcent>` dans
tools/coverage/thresholds.txt ; avec un seuil, le gate échoue (code de sortie 1) quand la
couverture de lignes mesurée est en dessous. Sans ligne, le gate produit le rapport et
réussit.

## Command

```text
just coverage-python
```

La recette exécute le script de gate `tools/gates/coverage_python.py` avec `uv run --frozen
python`.

## Parameters

Aucun via la recette. Le script accepte `--root DIR` (les tests utilisent des arbres de
fixtures et des repos scratch construits à l'exécution).

## Exit codes

Le contrat maison 0/1/2.

- 0 : le rapport est produit (la suite est verte ; le seuil est atteint ou aucun seuil n'est
  fixé - report-first à l'adoption).
- 1 : un constat - la suite est rouge ou la couverture est sous le seuil configuré.
- 2 : une erreur opérationnelle - pytest manque, coverage.py manque, le rapport n'est pas
  produit, un fichier thresholds faux.

## Findings and fix

Une suite rouge : corriger les tests en échec. Une couverture sous le seuil : augmenter la
couverture ou baisser la ligne de seuil dans tools/coverage/thresholds.txt (une décision du
propriétaire, fixée depuis la base mesurée). Sans ligne de seuil, le gate rapporte seulement.

## CI job mapping

Le job CI `coverage-python` exécute `just coverage-python` avec un timeout de 20 minutes ;
l'identifiant du job est le nom de la recette. Le job appartient à ci.yml ; ce repository
porte pyproject.toml, le gate tourne ici.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Mises à jour

<!-- Entrée la plus récente d'abord -- insérer les nouvelles entrées directement sous ce commentaire. -->

### 2026-12-29 20:58:59.745+00:00 - Le mécanisme coverage.py énoncé précisément

Le texte d'objet parlait du "motif vulture : le gate exécute `uv run --with`" (tour de
correction de la re-revue feat-6, point 2 - achèvement du balayage D34) : le gate exécute
`uv run --frozen --with coverage==<version>` dans l'environnement du projet - une version
d'outil épinglée exécutée par uv, PAS uvx (le motif vulture épingle un appel uvx). Le
commentaire de versions.env, le docstring et le print de coverage_python.py, le
commentaire de check_pins.py, la TXT des versions d'outils CI et le README du pack python
énoncent le mécanisme précisément (décision D34, achevée dans ce tour).

### 2026-12-29 08:29:54.927+00:00 - Créé

La TXT de recette du gate `coverage-python` (feat-6, REQ-008) : objet, commande, paramètres, codes de sortie, interprétation et correction des constats, correspondance de job CI.
