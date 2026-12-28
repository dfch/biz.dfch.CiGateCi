---
classification: null
created: '2026-12-27T20:44:13.170+01:00'
id: e8a902ed-d76d-4f79-aa4a-5904e8ccbd3e
status: draft
type: txt
updated: '2026-12-27T20:44:13.170+01:00'
version: 1.0.0
---

# Gate workflow-scan

Objet : les workflows, les actions locales et la configuration Dependabot n'ont aucun
constat de sécurité de zizmor (feat-1, REQ-005) - injection de modèle, permissions trop
larges, identifiants conservés après le checkout, et dans .github/dependabot.yml un
cooldown manquant. zizmor de ZIZMOR_VERSION (tools/versions.env) tourne avec uvx, hors
ligne - seulement les audits qui n'ont pas besoin de l'API GitHub - et est configuré par
.github/zizmor.yml (donné avec --config, pour qu'il s'applique aussi aux chemins hors
.github/).

## Command

```text
just workflow-scan
```

La recette lance le script de gate `tools/gates/workflow_scan.py` avec `uv run --frozen python`.

## Parameters

Aucun via la recette. Avec des chemins, le script analyse les chemins donnés au lieu de
l'arborescence .github/ du repository (les tests l'utilisent).

## Exit codes

- 0 : aucun constat zizmor. Un repository sans workflows ni actions locales passe avec le
  message "no workflows" - le chemin de fixture, pas un saut de ce repository.
- 1 : au moins un constat zizmor ; le rapport nomme l'identifiant d'audit, le fichier et
  la ligne.
- 2 : le gate ne peut pas décider - le zizmor épinglé ne peut pas tourner ou un chemin ne
  peut pas être lu.

## Findings and fix

Chaque constat porte l'identifiant d'audit zizmor et son indice de remédiation :
l'appliquer dans le workflow, l'action locale ou le fichier Dependabot nommé. Garder le
scan hors ligne : un audit qui a besoin de l'API GitHub n'est pas configuré ici, et un
constat n'est jamais fait taire en retirant la configuration.

## CI job mapping

Le job CI `workflow-scan` exécute `just workflow-scan` ; l'identifiant du job est le nom
de la recette. Le job appartient à l'ensemble obligatoire de gates.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Mises à jour

<!-- Entrée la plus récente d'abord -- insérer les nouvelles entrées directement sous ce commentaire. -->

### 2026-12-27 19:31:00.000+00:00 - Créé

La TXT de recette du gate `workflow-scan` (feat-4, REQ-002) : objet, commande, paramètres, codes de sortie, interprétation et correction des constats, correspondance de job CI.
