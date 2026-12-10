# Changelog

## Unreleased

- Jeu synthétique 200 pages avec 150 couvertures annotées, 50 pages bruit et test de 30 pages scellé avant l’entraînement.
- Lot séparé de 100 couvertures pour la mesure exacte des champs; titres et noms réservés à l’évaluation.
- Lot indépendant reconstruit avec 100 titres, auteurs et encadrants uniques; pages PNG contrôlées et archive chiffrée vérifiée. Empreinte mise à jour dans `docs/field_eval_archive.sha256`.
- Script de validation paramétrable avec `-PythonExe`; le test principal est protégé avant le 18 décembre 2026.
- Enveloppes ZIP authentifiées AES-256-GCM, hashes publics, contrôle du chemin d’extraction et rédaction des manifestes de test.
- Modèles MobileNetV3 + GRU, fusion, régression légère des quatre zones, OCR et génération de `catalogue.csv`.
- Contrats JSON, documentation des six équipes, gouvernance, tests unitaires et workflow CI ajoutés.
- Tests pytest/Ruff, entraînement, métriques, rapport PDF, historique Git et tags restent à vérifier ou produire.
