---
classification: null
created: '2026-12-29T09:32:28.760+01:00'
id: 59eb49d8-49ba-4661-935f-487da67b55e2
status: draft
type: txt
updated: '2026-12-29T09:32:28.760+01:00'
version: 1.0.0
---

# Recipe render-diagrams

Objet : le builder du gate diagrams (feat-6-gate-improvement-1-2-0, task 140.100 ; REQ-005 ;
le précédent GraphMgr et SpecVwr) : `just render-diagrams` exécute le script de gate
`tools/gates/diagrams.py` avec `--render` - il rend chaque source diagrams/**/*.puml HORS
LIGNE dans le container PlantUML épinglé par digest (PLANTUML_IMAGE de tools/versions.env) à
nouveau, écrit les SVG et retire les SVG orphelins (un SVG committé sans source *.puml). Ce
n'est PAS un gate et il n'a pas de job CI propre : il change l'arbre de travail ; le gate
diagrams compare (le gate ne change jamais un fichier).

## Command

```text
just render-diagrams
```

La recette exécute le builder `tools/gates/diagrams.py --render` avec `uv run --frozen
python`.

## Parameters

Aucun via la recette. Le script accepte `--root DIR` (les tests utilisent des arbres de
fixtures et des repos scratch construits à l'exécution).

## Exit codes

- 0 : les SVG sont écrits et les SVG orphelins retirés (ou le repository n'a pas de
  diagrammes - le builder n'a rien à faire).
- 1 : non utilisé - le builder n'a pas d'état de constat.
- 2 : une erreur opérationnelle - l'épinglage manque, Docker manque, un rendu a échoué.

## Findings and fix

Le builder rapporte ce qu'il a fait (les fichiers rendus et retirés). Après lui : committer
les SVG et relancer `just diagrams` - le gate doit réussir (il compare les bytes committés
avec le rendu).

## CI job mapping

Pas de job CI propre - le builder du gate diagrams (le précédent GraphMgr et SpecVwr : un
script, le flag --render ; le gate et le builder partagent un chemin de code).

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Mises à jour

<!-- Entrée la plus récente d'abord -- insérer les nouvelles entrées directement sous ce commentaire. -->

### 2026-12-29 08:29:54.927+00:00 - Créé

La TXT de recette du builder `render-diagrams` (feat-6, REQ-005) : objet, commande, paramètres, codes de sortie, interprétation et correction des constats, correspondance de job CI.
