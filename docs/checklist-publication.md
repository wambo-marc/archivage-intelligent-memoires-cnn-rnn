# Checklist de publication

À cocher avant de créer la release `v1.0` et pousser le dépôt :

- [x] E1 : 200 pages synthétiques documentées, provenance explicite; 150 couvertures annotées. Pas de données réelles ni de revendication d’accord humain.
- [x] E6 : split principal 15 % créé avant entraînement, stratifié, archive AES-256-GCM vérifiée; seul son SHA-256 est public.
- [x] Lot indépendant de 100 pages synthétiques créé et scellé, sans utilisation pour l’entraînement; hash public et 100 champs distincts par titre/auteur/encadrant.
- [ ] Mesurer réellement les quatre champs et les pages exactes sur les 100 pages avec les modèles entraînés ou documenter clairement le mode de repli.
- [ ] Aucun PDF source, image nominale, mot de passe, archive test chiffrée ou rapport d’erreurs identifiant une personne n’est staged.
- [ ] MobileNetV3 et GRU entraînés sur train/validation; fusion utilisée à l’inférence; poids requis présents.
- [ ] Régression des 4 boîtes entraînée et mode réellement exécuté consigné; métriques mAP calculées.
- [ ] Tesseract français/anglais installé; pipeline complet produit un `catalogue.csv` non vide à partir du test scellé.
- [ ] Test ouvert selon le calendrier du cours; métriques et audit de 30 erreurs reproduits depuis la révision publiée.
- [ ] Rapporter séparément le test principal de 30 pages et le lot indépendant de champs de 100 pages.
- [ ] `python -m pytest`, Ruff et CI passent sur le commit de release.
- [ ] Rapport PDF de cinq pages maximum rendu et relu visuellement; aucun crochet ni score inventé.
- [ ] `CHANGELOG.md` mis à jour; historique et tags `v0.1`, `v0.5`, `v1.0` présents.
- [ ] Dépôt GitHub public ou privé selon la consigne de classe, lien et tag `v1.0` remis avant le 20 décembre 2026 à 23 h 59 (heure de Paris).
