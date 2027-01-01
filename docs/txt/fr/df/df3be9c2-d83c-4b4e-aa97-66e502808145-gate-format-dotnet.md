---
classification: null
created: '2026-12-29T09:32:28.909+01:00'
id: df3be9c2-d83c-4b4e-aa97-66e502808145
status: draft
type: txt
updated: '2026-12-29T22:01:46.026+01:00'
version: 1.0.0
---

# Gate format-dotnet

Objet : le code C# suit .editorconfig (feat-6-gate-improvement-1-2-0, task 140.120 ; REQ-007 ;
le trio dotnet GraphMgr comme modèle, packs/dotnet/README.md). Le gate détecte les projets
dotnet à la racine du repository (les marqueurs de détection dead-code) : les solutions
(*.sln, *.slnx), sinon les projets (*.csproj). Un repository sans marqueur n'a pas de projet
dotnet ; le gate réussit avec une ligne informative (le motif dead-code "no language"). Pour
chaque ancrage il exécute le locked restore (`dotnet restore --locked-mode <anchor>` ; le
fichier de verrou packages.lock.json est committé - le modèle GraphMgr), puis `dotnet format
<anchor> --no-restore --verify-no-changes`. Le gate ne change jamais un fichier : il échoue
(code de sortie 1) quand le formatter changerait quelque chose.

La toolchain est le SDK .NET de global.json (le pack dotnet la documente ; l'action de setup
d'un repository consommateur l'installe).

## Command

```text
just format-dotnet
```

La recette exécute le script de gate `tools/gates/format_dotnet.py` avec `uv run --frozen
python`.

## Parameters

Aucun via la recette. Le script accepte `--root DIR` (les tests utilisent des arbres de
fixtures et des repos scratch construits à l'exécution).

## Exit codes

Le contrat maison 0/1/2.

- 0 : le code suit .editorconfig (ou le repository n'a pas de projet dotnet - le gate réussit
  sans rien vérifier avec une ligne informative).
- 1 : un constat - le formatter changerait quelque chose.
- 2 : une erreur opérationnelle - dotnet manque, un locked restore échoué.

## Findings and fix

Exécuter `dotnet format` (sans `--verify-no-changes`) pour appliquer le formatter, réviser
et committer les changements. Un repository sans projet dotnet réussit sans rien vérifier - le
gate est pour un repository consommateur qui en porte un.

## CI job mapping

Le job CI `format-dotnet` exécute `just format-dotnet` avec un timeout de 15 minutes ;
l'identifiant du job est le nom de la recette. Le job appartient à ci.yml ; il réussit
sans rien vérifier dans un repository sans projet dotnet.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Mises à jour

<!-- Entrée la plus récente d'abord -- insérer les nouvelles entrées directement sous ce commentaire. -->

### 2026-12-29 08:29:54.927+00:00 - Créé

La TXT de recette du gate `format-dotnet` (feat-6, REQ-007) : objet, commande, paramètres, codes de sortie, interprétation et correction des constats, correspondance de job CI.
