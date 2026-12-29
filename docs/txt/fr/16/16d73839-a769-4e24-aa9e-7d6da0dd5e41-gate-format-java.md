---
classification: null
created: '2026-12-29T09:32:39.929+01:00'
id: 16d73839-a769-4e24-aa9e-7d6da0dd5e41
status: draft
type: txt
updated: '2026-12-29T22:01:39.079+01:00'
version: 1.0.0
---

# Gate format-java

Objet : le code Java suit le formatter que le pom câble (feat-6-gate-improvement-1-2-0, task
140.120 ; REQ-007 ; le trio dotnet GraphMgr comme modèle, packs/java/README.md). Le gate
détecte le projet java à la racine du repository (les marqueurs de détection dead-code) :
pom.xml -> l'ancrage Maven ; build.gradle ou build.gradle.kts -> un marqueur Gradle. Un
repository sans marqueur n'a pas de projet java ; le gate réussit avec une ligne informative
(le motif dead-code "no language").

La toolchain du pack java est le Maven Wrapper (`./mvnw` épingle Maven ; le pack le
documente). Un marqueur Gradle sans pom.xml arrête le gate (code de sortie 2) : le pack
documente le Maven Wrapper, et le gate n'exécute jamais un appel qu'il ne documente pas - un
repository Gradle adapte la recette (packs/java/README.md).

La vérification de format exécute la vérification Spotless (`./mvnw --batch-mode
--no-transfer-progress spotless:check`) ; le gate vérifie d'abord que le pom référence
com.diffplug.spotless:spotless-maven-plugin (le précédent roe-manifest : un épinglage
d'outils manquant est une erreur opérationnelle avec une indication, jamais une
réussite silencieuse). Le gate ne change jamais un fichier : il échoue (code de sortie 1)
quand le formatter
changerait quelque chose.

## Command

```text
just format-java
```

La recette exécute le script de gate `tools/gates/format_java.py` avec `uv run --frozen
python`.

## Parameters

Aucun via la recette. Le script accepte `--root DIR` (les tests utilisent des arbres de
fixtures et des repos scratch construits à l'exécution).

## Exit codes

Le contrat maison 0/1/2.

- 0 : le code suit le formatter (ou le repository n'a pas de projet java - le gate réussit
  sans rien vérifier avec une ligne informative).
- 1 : un constat - le formatter changerait quelque chose.
- 2 : une erreur opérationnelle - un repository uniquement Gradle, pas de Maven Wrapper, le
  formatter non câblé, la vérification n'a pas pu tourner.

## Findings and fix

Exécuter `./mvnw spotless:apply` pour appliquer le formatter, réviser et committer les
changements. Un repository sans projet java réussit sans rien vérifier - le gate est pour un
repository consommateur qui en porte un.

## CI job mapping

Le job CI `format-java` exécute `just format-java` avec un timeout de 15 minutes ;
l'identifiant du job est le nom de la recette. Le job appartient à ci.yml ; il réussit
sans rien vérifier dans un repository sans projet java.

## Related documents

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard
- TXT 7818b7e6-24a4-4632-8616-a80d2eaa15c1: CI Tool Versions

## Mises à jour

<!-- Entrée la plus récente d'abord -- insérer les nouvelles entrées directement sous ce commentaire. -->

### 2026-12-29 08:29:54.927+00:00 - Créé

La TXT de recette du gate `format-java` (feat-6, REQ-007) : objet, commande, paramètres, codes de sortie, interprétation et correction des constats, correspondance de job CI.
