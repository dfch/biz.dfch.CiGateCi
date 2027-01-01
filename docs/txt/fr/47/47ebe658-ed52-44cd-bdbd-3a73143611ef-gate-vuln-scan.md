---
classification: null
created: '2026-12-29T09:32:18.345+01:00'
id: 47ebe658-ed52-44cd-bdbd-3a73143611ef
status: draft
type: txt
updated: '2026-12-29T09:32:18.345+01:00'
version: 1.0.0
---

# Gate vuln-scan

Objet : les vulnérabilités connues dans les dépendances (feat-6-gate-improvement-1-2-0, task
120.110 ; REQ-002) : OSV-Scanner sur les fichiers SBOM avec le level gate de baseline
SpecMgrDemo. Le gate est OPT-IN selon la décision D20 : les neuf gates obligatoires restent
hors ligne et universels ; ce gate a besoin du réseau (api.osv.dev et le téléchargement à
somme de contrôle du scanner ; OSV_SCANNER_VERSION/OSV_SCANNER_SHA256, Linux x86_64). Il lit
les fichiers SBOM build/sbom/*.cdx.json de `just sbom` (la recette a sbom comme prérequis,
donc les fichiers sont neufs) et la baseline tools/security/osv-baseline.txt (une ligne par
constat accepté : l'identifiant OSV et le paquet, `<id> <name>@<version>` ; le fichier doit
exister, aussi quand il n'a aucune ligne). Le level gate (la sémantique SpecMgrDemo) : un
constat Critical ou High arrête dans chaque cas (code de sortie 1), aussi si la baseline a
une ligne pour lui (une ligne de baseline de ces niveaux est une erreur de la feature) ; un
constat qui n'est pas dans la baseline arrête (code de sortie 1) ; une ligne de baseline sans
constat est un avertissement (code de sortie 0) ; une erreur d'outil arrête (code de sortie
1 - fail closed). Le niveau d'un constat est le score CVSS de base du groupe (max_severity :
9.0+ Critical, 7.0-8.9 High, 4.0-6.9 Medium, sous 4.0 Low), l'étiquette de la base de
données le relève quand elle est plus haute ; le rapport est écrit dans un fichier temporaire
et NON stocké dans le repository (le repository ne garde que les comptes et les identifiants
de constats).

## Command

```text
just vuln-scan
```

La recette exécute le script de gate `tools/gates/vuln_scan.py` avec `uv run --frozen
python`, après le prérequis `sbom`.

## Parameters

Aucun via la recette. Le script accepte `--root DIR` (les tests utilisent des arbres de
fixtures). La variable d'environnement OSV_SCANNER_BIN nomme un autre binaire de scanner et
sautle le téléchargement (la couture de test).

## Exit codes

La déviation du contrat maison 0/1/2, épinglée par REQ-002 (décision D23(c)) : le gate ÉCHOUE
FERMÉ (fail closed) et sort par 1 dans chaque mode d'échec - il ne sort jamais par 2.

- 0 : le level gate a réussi - aucun constat, ou chaque constat est dans la baseline et
  aucun n'est Critical ou High (les lignes de baseline périmées avertissent ; la baseline
  peut être rendue plus petite).
- 1 : le gate arrête - un constat Critical ou High, un constat qui n'est pas dans la
  baseline, ou n'importe quel mode d'échec : une erreur d'outil, une entrée manquante (le
  dossier SBOM, le fichier de baseline), un téléchargement avec une autre somme de contrôle,
  un SBOM vide, une ligne de baseline fausse ou en double, une vulnérabilité que aucun groupe
  ne nomme. Les messages sur stderr disent quel arrêt c'était.

## Findings and fix

Le gate affiche les constats avec le niveau, l'identifiant, le paquet et l'état (baseline ou
NEW) ; il n'affiche aucun texte de conseil. Un constat Critical ou High arrête dans chaque
cas : corriger ou mettre à jour la dépendance, sinon l'arrêt tient. Un nouveau constat qui
n'est pas Critical ou High : l'accepter avec une ligne de baseline `<identifiant OSV>
<paquet>@<version>` dans tools/security/osv-baseline.txt (une décision du propriétaire), ou
corriger la dépendance. Une ligne de baseline périmée (l'avertissement) : retirer la ligne.
Une ligne de baseline pour un constat Critical ou High est une erreur de la feature : la
retirer (la baseline ne doit avoir aucune ligne de ces niveaux).

## CI job mapping

Le job CI `vuln-scan` exécute `just vuln-scan` avec un timeout de 20 minutes (le réseau :
api.osv.dev et le téléchargement du scanner) ; l'identifiant du job est le nom de la recette.
Le gate est opt-in selon D20 : un repository consommateur l'active dans son propre justfile
et sa propre CI (adoption par recette seulement, pas d'interrupteur au niveau du standard) ;
l'ensemble obligatoire reste hors ligne et universel.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Mises à jour

<!-- Entrée la plus récente d'abord -- insérer les nouvelles entrées directement sous ce commentaire. -->

### 2026-12-29 08:29:54.927+00:00 - Créé

La TXT de recette du gate `vuln-scan` (feat-6, REQ-002) : objet, commande, paramètres, codes de sortie, interprétation et correction des constats, correspondance de job CI.
