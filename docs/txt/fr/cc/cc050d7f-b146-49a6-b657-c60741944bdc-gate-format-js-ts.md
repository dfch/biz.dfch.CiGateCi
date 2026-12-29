---
classification: null
created: '2026-12-29T09:32:40.103+01:00'
id: cc050d7f-b146-49a6-b657-c60741944bdc
status: draft
type: txt
updated: '2026-12-29T22:01:45.919+01:00'
version: 1.0.0
---

# Gate format-js-ts

Objet : le code JavaScript / TypeScript suit la vérification de format du projet (feat-6-gate-
improvement-1-2-0, task 140.120 ; REQ-007 ; le trio dotnet GraphMgr comme modèle,
packs/js-ts/README.md). Le gate détecte le projet js-ts à la racine du repository (le
marqueur de détection dead-code) : package.json. Un repository sans le marqueur n'a pas de
projet js-ts ; le gate réussit avec une ligne informative (le motif dead-code "no language").

La toolchain du pack js-ts est pnpm (le pack la documente).

Le gate fait l'installation verrouillée (`pnpm install --frozen-lockfile --ignore-scripts` ;
le fichier de verrou pnpm-lock.yaml est committé - le "locked restore" du modèle GraphMgr) et
exécute ensuite la vérification de format du projet : `pnpm run format:check`. Le gate
vérifie d'abord que package.json porte le script `format:check` (n'importe quel formatter -
prettier ou un autre - câblé par le repository consommateur ; le précédent roe-manifest : un
épinglage d'outils manquant est une erreur opérationnelle avec une indication, jamais une réussite
silencieuse). Le gate ne change jamais un fichier : il échoue (code de sortie 1) quand la
vérification changerait quelque chose.

## Command

```text
just format-js-ts
```

La recette exécute le script de gate `tools/gates/format_js_ts.py` avec `uv run --frozen
python`.

## Parameters

Aucun via la recette. Le script accepte `--root DIR` (les tests utilisent des arbres de
fixtures et des repos scratch construits à l'exécution avec un faux pnpm - le motif de la
phase 140).

## Exit codes

Le contrat maison 0/1/2.

- 0 : le code suit la vérification de format (ou le repository n'a pas de projet js-ts - le
  gate réussit sans rien vérifier avec une ligne informative).
- 1 : un constat - la vérification changerait quelque chose.
- 2 : une erreur opérationnelle - pnpm manque, pas de fichier de verrou, le script non câblé,
  l'installation échouée.

## Findings and fix

Exécuter le formatter que le repository câble (par exemple `pnpm run format`), réviser et
committer les changements. Un repository sans projet js-ts réussit sans rien vérifier - le gate
est pour un repository consommateur qui en porte un.

## CI job mapping

Le job CI `format-js-ts` exécute `just format-js-ts` avec un timeout de 15 minutes ;
l'identifiant du job est le nom de la recette. Le job appartient à ci.yml ; il réussit
sans rien vérifier dans un repository sans projet js-ts.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Mises à jour

<!-- Entrée la plus récente d'abord -- insérer les nouvelles entrées directement sous ce commentaire. -->

### 2026-12-29 08:29:54.927+00:00 - Créé

La TXT de recette du gate `format-js-ts` (feat-6, REQ-007) : objet, commande, paramètres, codes de sortie, interprétation et correction des constats, correspondance de job CI.
