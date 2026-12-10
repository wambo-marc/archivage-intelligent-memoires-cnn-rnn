# Changelog

## v0.1 — 2026-12-10

- Validation hébergée réussie sur un lot indépendant de 100 couvertures synthétiques; le jeu principal et son test de 30 pages restent scellés.
- Modèles MobileNetV3-Small et GRU entraînés 5 époques chacun; régression des zones entraînée 100 époques.
- Pipeline : 100 pages traitées sans erreur; rappel et précision sur les seules pages positives à 100 %.
- Extraction exacte : 294/400 champs (73,5 %), mais aucune page avec quatre champs tous exacts; mAP@0,5 de 0,905. Les limites OCR sont consignées dans le rapport.
- Poids, métadonnées, catalogue CSV, audit de 30 erreurs et rapport PDF de deux pages ajoutés sous `models/`, `results/sprint-v0.1/` et `output/pdf/`.
- Ruff et 25 tests pytest réussis dans GitHub Actions.
- Aucun scan réel, mot de passe ni archive du test principal n’est inclus dans les résultats publiés.

## Jalons suivants

- `v0.5` : 16 décembre 2026.
- `v1.0` : 20 décembre 2026, au plus tard à 23 h 59 (heure de Paris); inclure les résultats du test principal seulement après son ouverture autorisée le 18 décembre.
