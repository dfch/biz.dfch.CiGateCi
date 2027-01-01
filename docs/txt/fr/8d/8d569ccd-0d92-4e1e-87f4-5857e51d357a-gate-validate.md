---
classification: null
created: '2026-12-27T20:44:01.755+01:00'
id: 8d569ccd-0d92-4e1e-87f4-5857e51d357a
status: draft
type: txt
updated: '2026-12-27T20:44:01.755+01:00'
version: 1.0.0
---

# Gate validate

Objet : chaque document specmgr suivi du repository est valide. Le gate lint les fichiers
Markdown suivis sous `docs/` et `.specmgr/` avec `specmgr lint` de la SPECMGR_VERSION
épinglée (tools/versions.env) : une violation de schéma, une entrée `## Updates`
malformée ou un corps non analysable fait échouer le document qui la porte. Les fichiers
non suivis et ignorés par git ne sont pas vérifiés, et les fichiers Markdown qui ne sont
pas des documents specmgr sont comptés comme ignorés. Un run qui ne trouve aucun document
échoue : un gate qui ne vérifie rien ne protège rien.

## Command

```text
just validate
```

La recette lance le script de gate `tools/gates/validate.py` avec `uv run --frozen python`.

## Parameters

Aucun. La recette ne prend pas d'arguments et le script les rejette tous.

## Exit codes

- 0 : chaque document suivi passe `specmgr lint`.
- 1 : au moins un document a une erreur d'analyse ou de schéma ; le rapport nomme le
  fichier et l'erreur.
- 2 : le gate ne peut pas décider - une erreur d'utilisation, ou aucun document specmgr
  suivi trouvé.

## Findings and fix

Un constat est l'erreur de lint d'un document : corriger le document (la violation de
schéma signalée, une entrée Updates malformée, une section non analysable) et relancer
`just validate`. Le jeu de règles est la version specmgr épinglée ; un document qui
échoue seulement après un bump de version est un alignement de version pour le
propriétaire, pas une modification de document.

## CI job mapping

Le job CI `validate` (.github/workflows/ci.yml) exécute `just validate` après l'action de
setup ; l'identifiant du job est le nom de la recette. Le job appartient à l'ensemble
obligatoire de gates.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Mises à jour

<!-- Entrée la plus récente d'abord -- insérer les nouvelles entrées directement sous ce commentaire. -->

### 2026-12-27 19:31:00.000+00:00 - Créé

La TXT de recette du gate `validate` (feat-4, REQ-002) : objet, commande, paramètres, codes de sortie, interprétation et correction des constats, correspondance de job CI.
