# Rapport d’étape — Archivage intelligent des mémoires

**Projet de classe — CNN + RNN — 10 décembre 2026**  
**Groupe 12 — Traitement d’images — participant unique.**  
**Dépôt public : https://github.com/wambo-marc/archivage-intelligent-memoires-cnn-rnn**  
**Statut : brouillon technique, à compléter avec les résultats mesurés avant dépôt.**

## 1. Objectif et périmètre

Le projet vise à traiter un dossier de pages numérisées, repérer les pages de mémoire, localiser les champs d’une couverture, en lire le contenu et produire un catalogue CSV. Le dépôt comprend les contrats de données, la commande d’inférence, les modèles prévus, l’outillage de scellement, les scripts d’entraînement et d’évaluation, la documentation et une CI.

La version courante est un prototype reproductible sur des données synthétiques. Elle ne permet pas encore de conclure sur des archives universitaires réelles.

## 2. Données et gouvernance

Le jeu principal contient 200 pages synthétiques : 150 couvertures de mémoire et 50 pages de bruit. Le split est constitué avant entraînement : 140 pages d’entraînement, 30 de validation et 30 de test scellé. Les manifestes publics ne contiennent que les 170 pages train/validation. Le test contient 22 couvertures et 8 pages de bruit; il reste scellé jusqu’au 18 décembre 2026. Son empreinte publique est consignée dans `docs/test_archive.sha256`.

Un second lot indépendant contient 100 couvertures synthétiques réservées à la mesure de l’extraction. Les titres, auteurs et encadrants y sont uniques et distincts du vocabulaire d’entraînement; il n’a pas servi au train ni à la validation. Ses pages ont été rendues en PNG par le renderer bitmap JavaScript utilisé dans cette session. Son archive authentifiée AES-256-GCM contient les 100 images et deux manifestes; l’empreinte est dans `docs/field_eval_archive.sha256`.

Aucun scan réel, nom réel ou accord d’accès à des archives n’a été utilisé. Les annotations sont des vérités terrain synthétiques; l’accord inter-annotateurs humain ne s’applique donc pas. Les deux jeux ne représentent pas la diversité ni la qualité de vraies numérisations.

## 3. Méthode prévue

La classification d’image s’appuie sur MobileNetV3. Un GRU traite la transcription OCR fournie par le jeu de données; ses scores sont fusionnés à parts égales avec le score image lorsque les deux modèles sont disponibles. En mode dégradé, le pipeline emploie les modèles disponibles, puis un score de mots-clés si aucun poids de classification n’est présent.

Pour les quatre zones (titre, auteurs, encadrants, année), l’inférence privilégie YOLO si un poids existe, puis le régresseur de boîtes entraîné sur les annotations; des zones fixes sont utilisées comme repli. Le texte est lu avec Tesseract via `pytesseract`, puis normalisé avant l’écriture de `catalogue.csv`. Le mode employé est enregistré avec les prédictions afin de distinguer les résultats mesurés de ceux du repli.

Le test principal est stocké dans une enveloppe chiffrée AES-256-GCM autour d’un ZIP compressé. Le rapport final devra préciser les versions, la commande, le matériel, l’empreinte du jeu et la révision Git du run retenu.

## 4. Expériences et résultats

Les mesures de modèle ne sont pas encore disponibles. Aucun poids entraîné, score, catalogue issu du test ou audit d’erreurs n’est revendiqué dans cette étape.

| Mesure | Résultat mesuré | Seuil / règle |
|---|---:|---:|
| Rappel mémoire sur le test principal | À mesurer après le 18 décembre | 0,85 |
| mAP@0,5 sur le test principal | À mesurer après le 18 décembre | 0,40 ou repli justifié |
| Exactitude des champs sur 100 couvertures | À mesurer | 0,55 |
| Pages ayant les quatre champs exacts | À mesurer | Rapporter le décompte et le taux |

Une tentative de validation locale s’est arrêtée avant le premier test : Windows Defender a bloqué l’exécutable Python installé comme logiciel potentiellement indésirable. Par conséquent, pytest, Ruff, l’entraînement et l’évaluation du lot indépendant n’ont pas encore été exécutés. Le script `scripts/run_validation.ps1` accepte `-PythonExe` pour utiliser un interpréteur que Windows autorise; son option d’ouverture du test principal est protégée avant le 18 décembre.

## 5. Limites et suites

Il faut d’abord exécuter les tests, Ruff, l’entraînement et l’évaluation des 100 couvertures, puis consigner les métriques réellement produites. Le test scellé ne sera ouvert qu’au jalon du cours, le 18 décembre; ses résultats devront être rattachés à la révision Git utilisée. Le rapport final remplacera ce brouillon après revue du `catalogue.csv`, des métriques et de l’audit des erreurs.

Les résultats sur les gabarits synthétiques, y compris le lot indépendant de 100 pages, ne prédisent pas les performances sur de vrais scans. Toute absence de poids, indisponibilité OCR, métrique sous le seuil ou réduction du périmètre devra être explicitement documentée dans la version remise au plus tard le 20 décembre 2026 à 23 h 59 (heure de Paris).
