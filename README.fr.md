---
classification: null
created: '2026-12-27T20:42:36.137+01:00'
id: 58d81483-dcb0-439b-ac3c-b047dc272131
status: draft
type: txt
updated: '2027-01-01T06:59:42.117+01:00'
version: 1.0.0
---

# biz.dfch.CiGateCi

<!-- readme-source: ce fichier est la source de README.md, README.de.md et README.fr.md.
Ne pas modifier les copies générées ; modifier ce TXT et exécuter `just make-readme`
(décision D18). -->

Le standard interne pour les gates CI, et le squelette qui s'auto-vérifie qui l'implémente.
Ce repository est son premier adoptant : chaque gate qu'il définit s'exécute ici, en CI et
en local, via la même recette `just`.

Le standard est indépendant du langage. Il vérifie les repositories Java, C++, C#, Python,
JS/TS, Lua et SQL ; les outils CI qu'il pilote n'ont pas besoin d'être écrits dans la
langue du repository qu'ils vérifient.

## The contract in one paragraph

Chaque repository a un `justfile` à sa racine. Chaque gate est une recette `just`. Chaque
job CI exécute exactement un `just <recipe>`, et l'identifiant du job est le nom du gate.
La logique de gate vit dans des scripts de repository sous `tools/gates/`, jamais dans le
YAML des workflows. `tools/versions.env` est la source unique de vérité des versions
d'outils, et un gate `check-pins` impose que chaque endroit où une version est répétée
concorde avec lui. Les actions sont épinglées à des SHA de commit complets, les containers
par digest, les binaires téléchargés par somme de contrôle. La CI vérifie son setup
elle-même.

## Layout

| Chemin | Contenu |
|---|---|
| `justfile` | Les recettes de gate canoniques ; une recette par gate |
| `tools/versions.env` | La source unique de vérité des versions d'outils |
| `tools/gates/` | Les scripts de gate canoniques et leurs tests |
| `tools/standard.env`, `tools/standard-manifest.json` | Le marqueur : version de standard adoptée et son manifeste |
| `packs/` | Packs de langue : python, dotnet, java, js-ts, sql ; lua (référence) ; cpp (reporté) |
| `.github/workflows/` | La CI : un job par gate |
| `.github/actions/setup/` | L'action de setup composite (uv + just, épinglés) |
| `docs/` | Uniquement des documents SpecMgr : les deux SOP, la TXT de la table de versions, la TSK, les 44 TXT de recettes, le SET catalogue et la TXT README |
| `.specmgr/feat/` | Les plans de fonctionnalité |
| `README.md`, `README.de.md`, `README.fr.md` | Générés à partir des variantes TXT README : copies complètes byte-identiques (décision D18) |

## Adoption

Ce repository est un repository modèle GitHub, et `v1.0.0` est la première version publiée.
Un nouveau repository est généré à partir du modèle et peut exécuter les gates
immédiatement. Un repository existant adopte le standard via sa propre fonctionnalité de
migration ; la checklist d'adoption est la SOP "Adopting the CI Gate Standard" sous
`docs/`. La dérive est la responsabilité du repository consommateur : il embarque le
manifeste marqueur de la version qu'il a adoptée et le gate bloquant `check-standard`
détecte la dérive.

## Running the gates

Le run de gates local est les neuf obligatoires - `validate`, `commit-check`,
`check-pins`, `check-sudo`, `check-workflows`, `workflow-scan`, `secret-scan`,
`reuse-lint`, `check-standard` - plus `lint-python`, `test-gates`,
`check-translation-drift`, `check-translation-coverage` et `check-readme`. Installer just
une fois (`uv tool install rust-just==1.60.0`, le JUST_VERSION épinglé ; la CI installe uv
et just via l'action de setup), puis exécuter les recettes depuis la racine du repository :

```text
just validate
just commit-check
just check-pins
just check-sudo
just check-workflows
just workflow-scan
just secret-scan
just reuse-lint
just check-standard
just lint-python
just test-gates
just check-translation-drift
just check-translation-coverage
just check-readme
```

Vert signifie exit 0 sans constat ; la CI exécute les mêmes recettes, une par job, et
l'identifiant du job est le nom du gate. Deux lectures sont spéciales :
`check-translation-drift` et `check-translation-coverage` se terminent par 0 en mode WARN
par défaut - lire les lignes WARN (elles rapportent la dérive de traduction et
l'obsolescence ; les variantes manquantes et orphelines) ; et le mécanisme README est une
paire - `just make-readme` construit les README générés à partir des variantes TXT README,
`just check-readme` vérifie que les copies committées leur correspondent byte pour byte.
`verify-tools` est un diagnostic aux résultats dépendants de l'environnement (il prouve les
versions d'outils installées contre `tools/versions.env`) ; il ne fait pas partie du run
local - son job CI le prouve.

Les ajouts de v1.2.0 tournent de la même façon - une recette par gate, l'identifiant du job
est le nom du gate : `dead-code` (les outils dead-code par pack, blocking by default),
`diagrams` (les rendus SVG committés ; un repository sans diagrammes réussit),
`check-branch-flow` (une pull request vers main vient d'une branche `release/*` ; les
runs locaux réussissent), les neuf recettes trio par pack (`format-`/`build-`/`test-dotnet`,
`-java`, `-js-ts`), les quatre recettes de couverture (`coverage-python`,
`coverage-java`, `coverage-js-ts`, `coverage-dotnet` - report-first, pas de seuil à
l'adoption) et `breaking-changes` (le contrat OpenAPI ; seulement là où un contrat
existe). Un gate par pack réussit sans rien vérifier avec une ligne informative quand le
repository ne porte aucun projet de son pack (ce repository est python-only). Les recettes
supply-chain `sbom` (le builder), `vuln-scan` et `license-check` sont opt-in selon la
décision D20 et ont besoin du réseau ; `vuln-scan` et `license-check` sont des gates
adoptés avec un job CI propre, `sbom` est leur builder et n'en a pas, et `render-diagrams`
est le builder du gate diagrams. `property-test-java`, `property-test-js-ts`,
`mutation-java` et `mutation-js-ts` sont des recettes opt-in sur une cadence nocturne ou
manuelle - aucune des quatre n'a de job CI propre (le plan ancre leur cadence ; l'adoption
et la cadence sont par repository consommateur).

## Catalog

La référence par recette - objet, commande, paramètres, codes de sortie, interprétation et
correction des constats et correspondance de job CI des 44 recettes publiques - est le SET
catalogue :

SET 45ec586c-36ab-4c44-b2cb-dc7d79ba5bd7: CI Gate Catalog

## Status

Publié : `v1.0.0` (le tag et la release GitHub avec le manifeste marqueur). `v1.1.0` porte
la vérification des secrets betterleaks, la documentation des gates (une TXT par recette,
le SET catalogue, les README générés) et les traductions de/fr ; il livre le manifeste
marqueur via l'étape propriétaire `just release 1.1.0` (manifeste, tag, asset de release
GitHub). À partir de `v1.2.1`, une release demande deux étapes propriétaires :
`just release-prepare <version>` sur une branche `release/*` (manifeste, épinglage, commit
de release), puis après le merge vers `main`, `just release-publish <version>` sur `main`
(tag, asset de release GitHub) - les tags viennent uniquement de `main`. Voir
`.specmgr/feat/feat-4-v1-1-0-betterleaks-gate-documentation/README.md` pour le plan, le
journal des décisions et la liste de tâches, et la SOP d'adoption sous `docs/` pour savoir
comment adopter.

## License

MIT. Voir `LICENSE`, `LICENSES/MIT.txt` et `REUSE.toml`.

## Related documents

- SET 45ec586c-36ab-4c44-b2cb-dc7d79ba5bd7: CI Gate Catalog
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions
- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- SOP acf6bf2c-3863-4884-b951-fc65b509c10d: Adopting the CI Gate Standard

## Mises à jour

<!-- Entrée la plus récente d'abord -- insérer les nouvelles entrées directement sous ce commentaire. -->

### 2026-12-29 09:44:31.185+00:00 - La phrase de job CI du quickstart

La phrase du quickstart « aucun des builders et des recettes opt-in n'a de job CI propre »
contraissait la phrase précédente (tour de correction de la revue feat-6, constat E5) :
`vuln-scan` et `license-check` sont opt-in ET ont des jobs CI. La phrase distingue
désormais les gates supply-chain adoptés (jobs CI) des builders (`sbom`,
`render-diagrams`, pas de jobs) et des recettes property/mutation (cadence nocturne ou
manuelle, pas de jobs).

### 2026-12-29 08:34:00.000+00:00 - Le jeu de recettes de v1.2.0

Le quickstart "running the gates" porte les gates de v1.2.0 (le trio supply-chain, dead-code,
diagrams, check-branch-flow, les recettes trio par pack, les recettes de couverture,
breaking-changes et les recettes property/mutation opt-in) ; la section catalogue et les
lignes de layout comptent les 44 recettes publiques (feat-6, task 170.120).

### 2026-12-27 19:31:00.000+00:00 - Créé

La TXT README (feat-4, REQ-004 ; décision D18) : le contenu README du repository, le
quickstart "running the gates" et le pointeur vers le catalogue ; make-readme la copie
byte-identiquement vers README.md, README.de.md et README.fr.md.
