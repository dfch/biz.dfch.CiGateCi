---
classification: null
created: '2026-12-28T18:54:39.626+01:00'
id: 56e9b389-be88-4dac-ae4e-a0cf642df626
status: draft
type: tsk
updated: '2026-12-28T18:54:39.626+01:00'
version: 1.0.0
---

# CiGateCi v1.2.0 - gates supply chain et durcissement des gates

<!-- Contexte : le paquet de travail v1.2.0 pour le standard de gate CI, amorcé à la
clôture de feat-4 (2026-12-28). Il porte (a) les points supply chain reportés depuis le TSK
de passation v1.1.0 8c408671-d0ee-4db7-bc97-a407203ee2d0 (points 6-8) par la décision D20
de feat-4-v1-1-0-betterleaks-gate-documentation, (b) les constats de durcissement que les
trois reviews de feat-4 ont laissés ouverts comme non bloquants, et (c) le suivi de
dfch/biz.dfch.SpecMgr issue #349 (l'orthographe ss dans la table de headings de). v1.1.0
est publié (tag v1.1.0, la release GitHub avec l'asset manifeste) ; l'ensemble obligatoire
des gates est inchangé. Le propriétaire confirme les décisions de périmètre ouvertes avant
les points supply chain. -->

- [ ] Confirmer les décisions de périmètre ouvertes avec le propriétaire avant les points supply chain : le modèle opt-in de vuln-scan est décidé (D20) - confirmer le regroupement v1.2.0 et si les packs contracts et architecture viennent maintenant ou restent reportés (précédent D5)
- [ ] Ajouter la génération SBOM aux packs de langue (java : cyclonedx-maven-plugin ; js-ts et python : cdxgen) - TSK 8c408671 point 6
- [ ] Ajouter un gate vuln-scan exécutant OSV-Scanner sur le SBOM avec un gate de niveau baseline (le modèle SpecMgrDemo) - opt-in selon D20 ; l'ensemble obligatoire reste hors ligne et universel - TSK 8c408671 point 7
- [ ] Ajouter un gate license-check optionnel comparant les licences SBOM à une liste de licences autorisées - TSK 8c408671 point 8
- [ ] Durcir make-readme : valider les trois sources avant de copier (la construction atomique ; amélioration I2 de la troisième review feat-4)
- [ ] Ajouter les tests des branches de digest de verify-tools (le tag résout avec un digest correspondant, pas de RepoDigests, un digest différent ; les skips no-Docker et malformed-pin sont couverts - lacune de review)
- [ ] Rendre le marqueur readme-source spécifique (un token se terminant par deux-points ou des métadonnées de source structurées) et signaler les chemins de fichiers fautifs en cas d'ambiguïté (code smell de review)
- [ ] Traiter l'UTF-8 invalide dans tools/translation-languages.txt comme une configuration illisible (GateError, exit 2 - le parser attrape OSError mais pas UnicodeDecodeError ; lacune de review)
- [ ] Restreindre la sonde de table de headings du gate drift à ValueError au lieu de toute Exception (une erreur interne de résolution ou de packaging ne doit pas se dégrader en skip informationnel - code smell de review)
- [ ] Rejeter la langue source 'en' dans tools/translation-languages.txt (une variante EN obligatoire est nonsensée - amélioration de review)
- [ ] Optionnel : aligner la formulation de la Design Note make-readme du plan feat-4 avec le contrat d'implémentation (une source ambiguë sort aussi 1) - le plan feat-4 est historique ; n'intégrer la correction que si le plan est éditoré à nouveau
- [ ] Après la livraison de l'orthographe ss par specmgr dans sa table de headings (dfch/biz.dfch.SpecMgr issue #349) et l'arrivée d'un bump de version specmgr : basculer vers ss les deux headings SOP allemands conservés avec sharp s (« Sicherheit und Vorsichtsmaßnahmen ») dans les traductions allemandes, et re-synchroniser la variante allemande
- [ ] Publier v1.2.0 (just release 1.2.0)

## Mises à jour récentes

<!-- Entrée la plus récente d'abord -- insérer les nouvelles entrées directement sous ce commentaire. -->

### 2026-12-28T17:52:58.000Z - Créé

La liste de tâches v1.2.0, amorcée à la clôture de feat-4 : les points supply chain reportés
depuis TSK 8c408671 (points 6-8) par la décision D20, les constats de durcissement que les
trois reviews de feat-4 ont laissés ouverts comme non bloquants, et le suivi de l'orthographe
ss dans de.json (dfch/biz.dfch.SpecMgr issue #349). Rien n'est encore implémenté - ceci est
la passation pour un agent futur.
