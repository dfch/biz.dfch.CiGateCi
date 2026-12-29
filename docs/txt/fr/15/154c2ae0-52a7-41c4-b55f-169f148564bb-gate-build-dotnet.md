---
classification: null
created: '2026-12-29T09:32:28.960+01:00'
id: 154c2ae0-52a7-41c4-b55f-169f148564bb
status: draft
type: txt
updated: '2026-12-29T22:01:38.909+01:00'
version: 1.0.0
---

# Gate build-dotnet

Objet : les projets dotnet compilent en Release avec 0 avertissements (feat-6-gate-
improvement-1-2-0, task 140.120 ; REQ-007 ; le trio dotnet GraphMgr comme modèle,
packs/dotnet/README.md). Le gate détecte les projets dotnet à la racine du repository (les
marqueurs de détection dead-code) : les solutions (*.sln, *.slnx), sinon les projets
(*.csproj). Un repository sans marqueur n'a pas de projet dotnet ; le gate réussit avec une
ligne informative (le motif dead-code "no language"). Pour chaque ancrage il exécute le
locked restore (`dotnet restore --locked-mode <anchor>` ; le fichier de verrou
packages.lock.json est committé - le modèle GraphMgr), puis `dotnet build <anchor> -c Release
--no-restore /warnaserror` : configuration Release, avertissements comme erreurs
(Directory.Build.props peut définir TreatWarningsAsErrors, l'interrupteur rend le gate
autonome).

La toolchain est le SDK .NET de global.json (le pack dotnet la documente ; l'action de setup
d'un repository consommateur l'installe).

## Command

```text
just build-dotnet
```

La recette exécute le script de gate `tools/gates/build_dotnet.py` avec `uv run --frozen
python`.

## Parameters

Aucun via la recette. Le script accepte `--root DIR` (les tests utilisent des arbres de
fixtures et des repos scratch construits à l'exécution).

## Exit codes

Le contrat maison 0/1/2.

- 0 : les projets compilent en Release avec 0 avertissements (ou le repository n'a pas de
  projet dotnet - le gate réussit sans rien vérifier avec une ligne informative).
- 1 : un constat - la compilation échoue ou un avertissement est devenu une erreur.
- 2 : une erreur opérationnelle - dotnet manque, un locked restore échoué.

## Findings and fix

Corriger l'erreur de compilation ou l'avertissement que la compilation rapporte ;
l'interrupteur avertissements-comme-erreurs fait de chaque avertissement du compilateur un
arrêt. Un repository sans projet dotnet réussit sans rien vérifier - le gate est pour un
repository consommateur qui en porte un.

## CI job mapping

Le job CI `build-dotnet` exécute `just build-dotnet` avec un timeout de 15 minutes ;
l'identifiant du job est le nom de la recette. Le job appartient à ci.yml ; il réussit
sans rien vérifier dans un repository sans projet dotnet.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Mises à jour

<!-- Entrée la plus récente d'abord -- insérer les nouvelles entrées directement sous ce commentaire. -->

### 2026-12-29 08:29:54.927+00:00 - Créé

La TXT de recette du gate `build-dotnet` (feat-6, REQ-007) : objet, commande, paramètres, codes de sortie, interprétation et correction des constats, correspondance de job CI.
