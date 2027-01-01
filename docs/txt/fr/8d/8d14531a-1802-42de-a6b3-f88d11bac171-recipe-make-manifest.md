---
classification: null
created: '2026-12-27T20:44:32.617+01:00'
id: 8d14531a-1802-42de-a6b3-f88d11bac171
status: draft
type: txt
updated: '2027-01-01T07:00:08.222+01:00'
version: 1.0.0
---

# Recette make-manifest

Objet : construire tools/standard-manifest.json - le sha256 par fichier de chaque fichier
standard listé dans tools/standard-files.txt (feat-1, REQ-006 ; le marqueur). L'outil
affiche le sha256 du manifeste, qui va dans tools/standard.env comme
STANDARD_MANIFEST_SHA256. C'est une étape de build, pas un gate.

## Command

```text
just make-manifest
just make-manifest --write
just make-manifest --version 1.1.0 --write
```

## Parameters

`*args`, transmis à tools/release/make-manifest.py : `--version V` (la version de standard
à consigner ; défaut 0.0.0, la pré-release) et `--write` (écrire
tools/standard-manifest.json au lieu de l'afficher sur stdout).

## Exit codes

- 0 : le manifeste est généré (et son sha256 affiché).
- 1 : le manifeste ne peut pas être construit - tools/standard-files.txt est manquant (le
  chemin d'erreur propre du script).
- 2 : arguments invalides (argparse).

## Findings and fix

Pas un gate - il n'a pas de constats ; sa sortie est le manifeste et son sha256. La
régénération voyage avec le commit de fin de phase qui touche un fichier couvert par le
manifeste (le justfile, tools/gates/*.py et tools/release/*.py sont couverts par la
liste), pour que chaque frontière de phase garde check-standard vert ; la
standard_version consignée reste 0.0.0 jusqu'à ce que la recette release-prepare écrive la
version de release (cosmétique - check-standard ne lit jamais ce champ).

## CI job mapping

Aucun job CI - étape de build propriétaire/locale ; la recette release-prepare répète
la régénération sur la branche de release.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- SOP acf6bf2c-3863-4884-b951-fc65b509c10d: Adopting the CI Gate Standard

## Mises à jour

<!-- Entrée la plus récente d'abord -- insérer les nouvelles entrées directement sous ce commentaire. -->

### 2026-12-27 19:31:00.000+00:00 - Créé

La TXT de recette de `make-manifest` (feat-4, REQ-002) : objet, commande, paramètres, codes de sortie, interprétation et correction des constats, correspondance de job CI.
