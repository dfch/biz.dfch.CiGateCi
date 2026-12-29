---
classification: null
created: '2026-12-29T09:32:18.245+01:00'
id: d72a64e6-dc8c-4c12-b559-4f92f2df70b4
status: draft
type: txt
updated: '2026-12-29T09:32:18.245+01:00'
version: 1.0.0
---

# Recipe sbom

Objet : le builder du SBOM du trio supply-chain (feat-6-gate-improvement-1-2-0, task
120.100 ; REQ-002) : il produit les fichiers SBOM CycloneDX du repository dans build/sbom/
(la convention de sortie SpecMgrDemo build/sbom/*.cdx.json). Un SBOM par pack de langage que
le repository porte ; la détection lit les manifestes à la racine (le modèle SpecMgrDemo) :
python (pyproject.toml ou uv.lock) et js-ts (package.json) via cdxgen (le paquet npm
@cyclonedx/cdxgen, le CDXGEN_VERSION épinglé, installé dans build/tools/cdxgen avec npm,
profil de conformité des licences, les sélecteurs venv retirés) ; java (pom.xml) via le Maven
Wrapper avec le cyclonedx-maven-plugin épinglé (CYCLONEDX_MAVEN_PLUGIN_VERSION; le wrapper
épingle Maven, le Maven de la machine n'est jamais utilisé). Un repository sans manifeste
reçoit un SBOM valide avec `components: []` (project.cdx.json, la convention SpecMgrDemo).
Le script supprime d'abord les anciens fichiers *.cdx.json, pour qu'aucun ancien fichier
puisse passer pour le nouveau. C'est un builder, pas un gate : les gates vuln-scan et
license-check lisent les fichiers (sbom est leur prérequis dans le justfile ; il n'a pas de
job CI propre).

## Command

```text
just sbom
```

La recette exécute le script de builder `tools/gates/sbom.py` avec `uv run --frozen
python`.

## Parameters

Aucun via la recette. Le script accepte `--root DIR` (les tests utilisent des arbres de
fixtures).

## Exit codes

- 0 : les fichiers SBOM sont produits (un par pack détecté, ou le SBOM vide).
- 1 : non utilisé - le builder n'a pas d'état de constat ; un run échoué est une erreur
  opérationnelle.
- 2 : une erreur opérationnelle - un manifeste sans son outil ou son épinglage (cdxgen,
  l'installation npm, CYCLONEDX_MAVEN_PLUGIN_VERSION), ou un run échoué.

## Findings and fix

Le builder n'a pas de constats ; un arrêt nomme l'outil ou l'épinglage manquant. La
correction : câbler l'outil du pack (les README des packs documentent les chemins
d'installation - packs/java pour le cyclonedx-maven-plugin, packs/js-ts et packs/python pour
cdxgen) et relancer. Le réseau est nécessaire pour le premier run cdxgen (le profil de
conformité des licences interroge les registries).

## CI job mapping

Pas de job CI propre - le builder des gates vuln-scan et license-check (les deux gates ont
sbom comme prérequis dans le justfile ; leurs jobs CI l'exécutent avec eux).

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Mises à jour

<!-- Entrée la plus récente d'abord -- insérer les nouvelles entrées directement sous ce commentaire. -->

### 2026-12-29 08:29:54.927+00:00 - Créé

La TXT de recette du builder `sbom` (feat-6, REQ-002) : objet, commande, paramètres, codes de sortie, interprétation et correction des constats, correspondance de job CI.
