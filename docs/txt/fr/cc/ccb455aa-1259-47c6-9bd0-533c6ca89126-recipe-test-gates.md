---
classification: null
created: '2026-12-27T20:44:23.761+01:00'
id: ccb455aa-1259-47c6-9bd0-533c6ca89126
status: draft
type: txt
updated: '2026-12-27T20:44:23.761+01:00'
version: 1.0.0
---

# Recette test-gates

Objet : la suite de gates - chaque gate propre passe sur les bons exemples et échoue sur
les mauvais (pytest sur tests/, avec les arbres de fixtures sous tests/fixtures/), pour
qu'un gate cassé fasse échouer le repository qui le possède. La suite porte aussi les
tests de wrapper et les tests de repos brouillons ; les sondes Docker et uvx sautent
quand leur outil est absent, ce qui garde la suite hors ligne intacte.

## Command

```text
just test-gates
```

## Parameters

Aucun - la recette exécute l'appel pytest fixe (`uv run --frozen pytest`) ; les arguments
pytest ne sont pas transmis.

## Exit codes

- 0 : chaque test passe.
- 1 : au moins un test échoue (le code de sortie propre de pytest).
- Non-zéro aussi quand l'environnement verrouillé ne peut pas démarrer (un échec
  opérationnel de uv/pytest).

## Findings and fix

Le test en échec nomme le comportement de gate qui a cassé : corriger le script de gate
(ou la fixture que le test pilote) et relancer `just test-gates`. Un test qui échoue sur
une machine mais pas sur une autre pointe vers une sonde qui se comporte différemment
hors de Docker ou d'uvx - vérifier les marqueurs de saut avant de modifier le test.

## CI job mapping

Le job CI `test-gates` exécute `just test-gates` avec un timeout de 20 minutes ;
l'identifiant du job est le nom de la recette. La SOP nomme le job pour les repositories
qui portent des gates personnalisés (étape 5).

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard

## Mises à jour

<!-- Entrée la plus récente d'abord -- insérer les nouvelles entrées directement sous ce commentaire. -->

### 2026-12-27 19:31:00.000+00:00 - Créé

La TXT de recette de `test-gates` (feat-4, REQ-002) : objet, commande, paramètres, codes de sortie, interprétation et correction des constats, correspondance de job CI.
