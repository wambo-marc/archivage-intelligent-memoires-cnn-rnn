# Rapport d’étape — archivage intelligent des mémoires

**Sprint v0.1 — 10 décembre 2026**  
**Groupe 12 — Traitement d’images — participant unique.**  
**Dépôt public : https://github.com/wambo-marc/archivage-intelligent-memoires-cnn-rnn**  
**Rapport PDF : [rapport-sprint-v0.1.pdf](../output/pdf/rapport-sprint-v0.1.pdf)**

## 1. Objectif et périmètre

Le prototype repère les pages de mémoire, localise les champs d’une couverture, en lit le texte et produit un catalogue CSV. La version mesurée fonctionne sur des données synthétiques. Elle ne permet pas de conclure sur des archives universitaires réelles.

## 2. Données et gouvernance

Le jeu principal contient 200 pages synthétiques : 140 train, 30 validation et 30 test scellé. Le test comprend 22 couvertures et 8 pages de bruit; il n’a pas été ouvert pour ces résultats. Le lot indépendant contient 100 nouvelles couvertures positives, avec 400 champs attendus et des titres et noms réservés à l’évaluation. Il n’a servi ni au train ni à la validation.

Aucun scan réel ni donnée personnelle réelle n’a été utilisé. Les résultats et les annotations sont synthétiques. Ils ne représentent pas la diversité des scans réels ni leur qualité.

## 3. Méthode et exécution

MobileNetV3-Small et un GRU bidirectionnel classent les images et les transcriptions OCR; leurs scores sont fusionnés à l’inférence. Le régresseur localise les quatre zones (titre, auteurs, encadrants, année); Tesseract lit leur contenu en français et en anglais.

L’entraînement hébergé a utilisé Python 3.12.16, PyTorch 2.15.0, CPU, 5 époques pour chaque classifieur et 100 pour le régresseur. Le split utilisé comportait 140 pages train et 30 validation; le test principal est resté fermé. Ruff et les 25 tests pytest ont réussi. La révision entraînée est [90c58ec](https://github.com/wambo-marc/archivage-intelligent-memoires-cnn-rnn/commit/90c58ec7bacd089fcbb14bc08049a63c3176ad20).

## 4. Résultats mesurés

| Mesure sur les 100 couvertures indépendantes | Résultat |
| --- | ---: |
| Pages traitées sans erreur | 100/100 |
| Rappel / précision mémoire | 100 % / 100 % |
| Champs exactement extraits | 294/400 (73,5 %) |
| Pages avec les quatre champs exacts | 0/100 (0 %) |
| mAP@0,5 des quatre zones | 0,905 |
| AP@0,5 titre / auteurs / encadrants / année | 1,000 / 0,986 / 0,942 / 0,694 |
| Mode de localisation | Régression sur 100/100 pages |

Le lot ne contient que des couvertures positives; le rappel et la précision ne mesurent donc pas les faux positifs sur les pages de bruit. Le taux exact des champs dépasse 55 %, mais aucune page n’a les quatre champs exacts. Les sorties OCR du catalogue montrent encore des titres tronqués ou mal reconnus. Le score de localisation est élevé sur ces gabarits synthétiques et ne suffit pas à garantir une extraction fiable en conditions réelles.

Les classifieurs atteignent 100 % d’exactitude sur la validation synthétique. Ce score provient de seulement 30 pages de validation et n’est pas une estimation de performance sur des archives réelles.

## 5. Livrables et limites

Le workflow [GitHub Actions #4](https://github.com/wambo-marc/archivage-intelligent-memoires-cnn-rnn/actions/runs/48527047806) a réussi. Les poids, les métriques, le CSV et l’audit de 30 erreurs figurent sous `results/sprint-v0.1/`; le rapport PDF de deux pages est sous `output/pdf/`. Les métadonnées indiquent les versions, la graine, les empreintes de modèles et du lot d’évaluation. Aucun mot de passe n’est enregistré.

Le test scellé du jeu principal demeure à mesurer à partir du 18 décembre 2026. Une validation avec des documents réels autorisés reste nécessaire. L’exactitude de toutes les données d’une couverture doit progresser avant de considérer l’extraction comme satisfaisante.