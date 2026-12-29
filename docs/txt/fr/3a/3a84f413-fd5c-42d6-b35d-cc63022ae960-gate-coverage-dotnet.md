---
classification: null
created: '2026-12-29T09:32:52.618+01:00'
id: 3a84f413-fd5c-42d6-b35d-cc63022ae960
status: draft
type: txt
updated: '2026-12-29T22:01:39.257+01:00'
version: 1.0.0
---

# Gate coverage-dotnet

Objet : le rapport de couverture du pack dotnet avec coverlet, REPORT-FIRST (feat-6-gate-
improvement-1-2-0, task 150.100 ; REQ-008 ; le modèle report-first SpecMgrDemo,
packs/dotnet/README.md). Le gate détecte les projets dotnet à la racine du repository (les
marqueurs de détection dead-code) : les solutions (*.sln, *.slnx), sinon les projets (*.csproj).
Un repository sans marqueur n'a pas de projet dotnet ; le gate réussit avec une ligne
informative (le motif dead-code "no language"). Pour chaque ancrage il exécute le locked
restore (`dotnet restore --locked-mode <anchor>` ; le fichier de verrou packages.lock.json
est committé - le modèle GraphMgr), puis les tests avec le collector coverlet : `dotnet test
<anchor> -c Release --no-restore --collect:XPlat Code Coverage`. Les projets de test portent
coverlet.collector (les templates du SDK le câblent par défaut ; la version est celle du
repository - le pack dotnet épingle ses références NuGet dans le csproj). La suite doit être
verte : une suite rouge arrête le gate (code de sortie 1). Il produit le rapport (le
livrable) : les fichiers coverage.cobertura.xml sous TestResults/ (la sortie du collector ;
le repository consommateur garde le dossier hors de git) et affiche la couverture de lignes
de chaque rapport et l'agrégat.

REPORT-FIRST (le plan, REQ-008) : pas de seuil à l'adoption. Un repository consommateur
fixe le seuil depuis sa base mesurée : une ligne `dotnet <pourcent>` dans
tools/coverage/thresholds.txt ; avec un seuil, le gate échoue (code de sortie 1) quand la
couverture de lignes mesurée est en dessous. Sans ligne, le gate produit le rapport et
réussit.

## Command

```text
just coverage-dotnet
```

La recette exécute le script de gate `tools/gates/coverage_dotnet.py` avec `uv run --frozen
python`.

## Parameters

Aucun via la recette. Le script accepte `--root DIR` (les tests utilisent des arbres de
fixtures et des repos scratch construits à l'exécution).

## Exit codes

Le contrat maison 0/1/2.

- 0 : le rapport est produit (la suite est verte ; le seuil est atteint ou aucun seuil n'est
  fixé - report-first à l'adoption).
- 1 : un constat - la suite est rouge ou la couverture est sous le seuil configuré.
- 2 : une erreur opérationnelle - dotnet manque, un locked restore échoué, aucun rapport de
  couverture produit, un fichier thresholds faux.

## Findings and fix

Une suite rouge : corriger les tests en échec. Une couverture sous le seuil : augmenter la
couverture ou baisser la ligne de seuil dans tools/coverage/thresholds.txt (une décision du
propriétaire, fixée depuis la base mesurée). Sans ligne de seuil, le gate rapporte seulement.

## CI job mapping

Le job CI `coverage-dotnet` exécute `just coverage-dotnet` avec un timeout de 15 minutes ;
l'identifiant du job est le nom de la recette. Le job appartient à ci.yml ; il réussit
sans rien vérifier dans un repository sans projet dotnet.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Mises à jour

<!-- Entrée la plus récente d'abord -- insérer les nouvelles entrées directement sous ce commentaire. -->

### 2026-12-29 08:29:54.927+00:00 - Créé

La TXT de recette du gate `coverage-dotnet` (feat-6, REQ-008) : objet, commande, paramètres, codes de sortie, interprétation et correction des constats, correspondance de job CI.
