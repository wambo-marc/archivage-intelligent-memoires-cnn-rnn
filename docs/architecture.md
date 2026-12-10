# Architecture technique

## Parcours des données

1. E1 inscrit les documents autorisés ou synthétiques dans documents.json et produit annotations.json. Chaque ligne possède un identifiant stable, un split par document, une provenance et une transcription contrôlée. Le split synthétique répartit les pages par type et, pour les mémoires, par année; sur 200 pages, 30 sont test, 30 validation et 140 entraînement.
2. E2 reçoit les images et transcriptions de train/validation. MobileNetV3 calcule un score image; le GRU bidirectionnel calcule un score texte. L’inférence fusionne les deux scores à parts égales. En mode dégradé, les scores absents sont signalés dans predictions.json.
3. E3 localise titre, auteurs, encadrants et année. Le modèle de référence est YOLOv8n; le dépôt implémente une régression légère MobileNetV3 entraînable comme repli. Sans poids, des zones fixes fournissent une démonstration dégradée.
4. E4 découpe les boîtes et appelle Tesseract avec français/anglais. L’extraction normalise les champs et calcule une confiance simple selon le nombre de champs renseignés.
5. E5 appelle une seule fonction de pipeline et écrit predictions.json, extraction.json, errors.json et catalogue.csv.
6. E6 ouvre l’archive chiffrée du test principal uniquement au checkpoint prévu et mesure rappel/mAP. Un deuxième archive chiffrée contient 100 nouvelles couvertures synthétiques, réservées au calcul du score d’extraction sur 100 pages.

## Fusion de classification

Si les deux scores appris existent :

score_memoire = 0,5 × score_cnn + 0,5 × score_texte

La décision utilise le seuil 0,5. Si un modèle est absent, l’autre score est utilisé et le champ mode indique image_only ou text_only. Si aucun poids n’existe, le pipeline emploie une heuristique OCR, publie score_memoire séparément, fixe score_cnn à 0,5 et inscrit mode=heuristic; cette sortie n’est pas une prédiction CNN/GRU et ne peut pas être revendiquée comme résultat du modèle.

## Repli de localisation

Le modèle ZoneRegressor prédit 16 nombres : quatre coordonnées normalisées pour chacune des quatre zones. Il utilise MobileNetV3-small sans poids externes et une perte Smooth L1. Les coordonnées sont entraînées uniquement sur les annotations complètes de train; la validation choisit le meilleur checkpoint. Le pipeline préfère un fichier yolo.pt s’il est disponible, puis zone_regressor.pt, puis les zones fixes. Chaque prédiction conserve `localization_mode` (`yolo`, `regression`, `fixed` ou `not_applicable`) pour documenter le chemin réellement exécuté. Le YOLO ne garde au plus qu’une boîte par classe (confiance maximale) ; les détections dupliquées ne gonflent donc pas artificiellement le nombre de zones.

## Mesures

- Classification : rappel et précision sur la classe mémoire.
- Champs : exactitude normalisée par champ sur les pages de mémoires.
- Boîtes : AP à IoU 0,5 par zone et moyenne des AP.
- Les métriques de validation sont conservées à part des métriques du test. Le test reste scellé avant son ouverture.

## Flux d’échange

documents.json → E2/E3 → predictions.json → E4 → extraction.json → E5 → catalogue.csv

annotations.json alimente l’entraînement et la validation; ses lignes de test et les images de test sont rangées dans une enveloppe AES-256-GCM avant le développement des modèles. Le format binaire `AMAE1` contient les paramètres PBKDF2, le salt, le nonce et le ZIP chiffré avec authentification GCM.
