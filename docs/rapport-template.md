# Rapport — archivage intelligent des mémoires

Gabarit à remplacer par les résultats réels avant livraison. Maximum cinq pages. Supprimer les crochets et toute section incomplète. Ne jamais laisser de valeur inventée.

## 1. Objectif et périmètre

Décrire le besoin, la version sprint et le périmètre réellement livré.

## 2. Données et gouvernance

- Origine : [archives avec accord écrit / jeu synthétique]
- Taille : [nombre réel de pages et répartition]
- Annotation : [nombre de pages et accord vérifié]
- Split et scellement : [méthode, date, empreinte SHA-256]
- Limites de confidentialité : [mesures appliquées]

## 3. Méthode

Décrire MobileNetV3, GRU entraîné sur les transcriptions E1, fusion, localisation (YOLOv8n ou régression), OCR et génération du catalogue.

## 4. Expériences et résultats

| Mesure | Résultat réel | Seuil du brief |
|---|---:|---:|
| Rappel mémoire | [à mesurer] | 0,85 |
| mAP@0,5 | [à mesurer] | 0,40 ou repli justifié |
| Champs exacts (par champ) | [à mesurer] | 55 % |
| Pages avec les quatre champs exacts | [à mesurer] | à préciser |

Indiquer le tag Git, la commande, les versions, le matériel, le split utilisé, le nombre de pages réellement évaluées et les fichiers de métriques. Ne jamais extrapoler 30 pages à 100. Les chiffres du test ne sont renseignés qu’après ouverture le 18 décembre.

## 5. Analyse des erreurs et conclusion

Résumer l’audit de 30 erreurs, les limites, les replis utilisés et les livrables reproductibles. Préciser toute réduction de taille du jeu ou tout mode synthétique. Les scores sur données synthétiques ne décrivent pas la performance attendue sur de vrais scans d’archives.
