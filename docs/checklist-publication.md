# Checklist de publication

Projet du **Groupe 12 — Traitement d’images — participant unique**. Dépôt public : <https://github.com/wambo-marc/archivage-intelligent-memoires-cnn-rnn>.

## Sprint v0.1 — état du 10 décembre 2026

- [x] Dépôt public créé et identifié comme Groupe 12, Traitement d’images, participant unique.
- [x] Jeu principal de 200 pages synthétiques documenté : 140 train, 30 validation et 30 test scellé; empreinte publique.
- [x] Lot indépendant de 100 couvertures synthétiques évalué sans usage train/validation.
- [x] MobileNetV3, GRU et régresseur de zones entraînés; poids et métadonnées ajoutés au dépôt.
- [x] Pipeline OCR/localisation exécuté sur 100 pages; 100 traitées, 0 erreur; CSV, métriques et audit de 30 erreurs archivés.
- [x] Mesures publiées : 294/400 champs exacts (73,5 %), 0/100 pages avec quatre champs exacts, mAP@0,5 de 0,905.
- [x] Ruff et 25 tests pytest réussis dans le workflow hébergé.
- [x] Rapport PDF généré et vérifié à 2 pages, sous la limite de 5; pages rendues en PNG dans l’artefact du workflow.
- [x] Résultats v0.1 distingués du test principal encore scellé.
- [x] Relecture visuelle des deux pages du PDF confirmée; texte lisible et tableaux sans chevauchement.
- [x] Release publique et tag `v0.1` créés sur le commit vérifié; [ouvrir la release](https://github.com/wambo-marc/archivage-intelligent-memoires-cnn-rnn/releases/tag/v0.1).

## À terminer pour v1.0

- [ ] Conserver le test principal scellé jusqu’au 18 décembre 2026.
- [ ] À partir du 18 décembre, ouvrir le test principal selon les consignes, mesurer ses 30 pages et refaire l’audit de 30 erreurs.
- [ ] Rapporter séparément le test principal de 30 pages et le lot indépendant de 100 couvertures.
- [ ] Améliorer ou documenter les erreurs d’OCR : 73,5 % des champs sont exacts, mais 0 page sur 100 a ses quatre champs exacts.
- [ ] Relancer tests, Ruff et CI sur le commit final; vérifier les poids, le CSV, les métriques et le rapport.
- [ ] Mettre à jour le rapport à cinq pages maximum et vérifier visuellement chaque page rendue.
- [ ] Créer les jalons `v0.5` le 16 décembre et `v1.0` le 20 décembre 2026 au plus tard à 23 h 59, heure de Paris.
- [ ] Remettre le lien public du dépôt et du tag final selon le canal du cours.