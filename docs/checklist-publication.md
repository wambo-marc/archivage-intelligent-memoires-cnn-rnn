# Checklist de publication

Projet du **Groupe 12 — Traitement d’images — participant unique**. Dépôt public : <https://github.com/wambo-marc/archivage-intelligent-memoires-cnn-rnn>.

## Réalisé — sprint v0.1, 10 décembre 2026

- [x] Dépôt public créé; le groupe, la spécialité et le participant unique sont indiqués.
- [x] Jeu principal de 200 pages synthétiques documenté : 140 train, 30 validation et 30 test scellé.
- [x] Jeu indépendant de 100 couvertures positives généré et évalué; aucun usage au train ou à la validation.
- [x] MobileNetV3, GRU et régresseur entraînés; poids, code, métriques, CSV et audit archivés.
- [x] Correctif OCR évalué par le workflow hébergé [#5](https://github.com/wambo-marc/archivage-intelligent-memoires-cnn-rnn/actions/runs/48535022986); Ruff et 25 tests pytest réussis.
- [x] Mesures corrigées publiées : 377/400 champs exacts (94,25 %), 79/100 pages avec quatre champs exacts, mAP@0,5 de 0,9132309.
- [x] Rapport PDF actualisé généré; deux pages (limite : cinq). Les aperçus PNG sont conservés dans l’artefact du workflow.
- [x] Test principal toujours scellé; aucune de ses métriques n’est revendiquée.
- [x] Tag et release publique v0.1 conservés comme première baseline, avant le correctif OCR.
- [x] Documentation corrigée dans la [PR #2](https://github.com/wambo-marc/archivage-intelligent-memoires-cnn-rnn/pull/2); CI réussie et changements fusionnés sur main.
- [x] Jalons GitHub créés : [v0.5 — 16 décembre](https://github.com/wambo-marc/archivage-intelligent-memoires-cnn-rnn/milestone/1) et [v1.0 — 20 décembre](https://github.com/wambo-marc/archivage-intelligent-memoires-cnn-rnn/milestone/2).

## Démonstration de bout en bout — J4, 11 décembre 2026

- [x] Guide de démonstration de 10 minutes préparé dans [demo-j4-pipeline.md](demo-j4-pipeline.md); il utilise cinq pages publiques synthétiques de chaque classe.
- [x] Le workflow hébergé [#6](https://github.com/wambo-marc/archivage-intelligent-memoires-cnn-rnn/actions/runs/48742875593) a été relancé le 12 décembre sur le commit 04e0e619cc092fb0d6d1db6773f221af45687bda; le dernier passage a réussi en 6 min 52 s, Ruff et les 27 tests pytest compris.
- [x] Démonstration : 10 pages publiques traitées, 10 lignes dans catalogue.csv, 0 erreur; classification fusionnée CNN/GRU et localisation par régression ou not_applicable selon la classe.
- [x] Le test principal scellé n’a pas été ouvert. Le PDF généré pendant le run fait deux pages.
- [x] Évaluation indépendante de 100 couvertures lors de la relance du 12 décembre : 377/400 champs exacts (94,25 %), 79/100 pages avec quatre champs exacts, mAP@0,5 = 0,913; la localisation utilise la régression sur les 100 couvertures. Cette mesure correspond au dernier passage du run #6.
- [x] L’artefact du dernier passage contient le rapport, ses aperçus, les sorties de démonstration, les métriques et les poids : [télécharger l’artefact](https://github.com/wambo-marc/archivage-intelligent-memoires-cnn-rnn/actions/runs/48742875593/artifacts/16606214280), 10,4 Mo, SHA-256 43a0e0ce6716193f6370768abba0cb97b02f14fc1c4756c28eded8bed309117a.
- [ ] Obtenir l’approbation requise d’une autre personne ayant accès en écriture, puis fusionner la [PR #3](https://github.com/wambo-marc/archivage-intelligent-memoires-cnn-rnn/pull/3); les changements J4 sont encore sur la branche de la PR.

## Annotations complètes et réentraînement — J5, 12 décembre 2026

- [x] Le jeu public synthétique comprend 170 documents et 170 annotations correspondantes : 140 train et 30 validation, avec 128 mémoires et 42 pages de bruit. Le test `test_public_synthetic_dataset_is_complete_and_redacted` vérifie que chacune des 128 couvertures de mémoire publiques possède exactement quatre boîtes (`titre`, `auteurs`, `encadrants`, `annee`). Les annotations sont générées synthétiquement; aucun accord humain inter-annotateurs n’est revendiqué.
- [x] Le test principal reste séparé : le manifeste public ne contient que les splits train/validation; `train_all` refuse tout document de split `test` et échoue si une annotation manque. Les 30 pages du test scellé (22 mémoires, 8 pages de bruit) n’ont pas été ouvertes.
- [x] `train_all` entraîne le classifieur d’images, le GRU à partir des transcriptions de référence et le régresseur de zones; ce dernier n’utilise que les lignes dotées des quatre labels exacts. Le run hébergé #6 du 12 décembre a terminé l’entraînement et l’évaluation avec succès : 140 pages train, 30 validation, 5 époques pour les classifieurs, 100 pour les zones, exécution CPU. Le test principal n’a pas été utilisé.
- [x] Les 27 tests, dont le contrôle de complétude du jeu synthétique, et Ruff passent dans le workflow. Les poids et métriques entraînés sont archivés dans l’artefact du dernier passage indiqué ci-dessus.

## À terminer pour v1.0

- [ ] Relire visuellement le PDF actualisé avant la remise; le run #6 a confirmé sa génération et ses deux pages, mais l’aperçu n’a pas encore été relu humainement.
- [ ] Garder le test principal fermé jusqu’au 18 décembre 2026.
- [ ] À partir du 18 décembre, suivre les consignes du cours pour ouvrir et mesurer les 30 pages du test principal; rapporter ces résultats séparément du lot indépendant de 100 couvertures.
- [ ] Vérifier les poids, le CSV, les métriques, le rapport et les tests sur le commit final.
- [ ] Publier le tag v0.5 au jalon du 16 décembre et le tag final v1.0 au plus tard le 20 décembre 2026 à 23 h 59 (heure de Paris).
- [ ] Remettre le lien du dépôt et du tag final selon le canal du cours.
