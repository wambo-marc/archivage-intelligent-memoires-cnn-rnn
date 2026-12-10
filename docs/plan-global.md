# Plan global — toutes les équipes

Échéance de dépôt : dimanche 20 décembre 2026 à 23 h 59. Le dépôt distant fait foi. Le premier objectif est une chaîne de bout en bout qui fonctionne en mode dégradé; les gains de métriques viennent ensuite.

## Responsabilités et dépendances

| Équipe | Travail | Sorties | Dépend de |
|---|---|---|---|
| E1 Données | Collecte de 200 pages (150 couvertures, 50 bruit), annotation de 150 couvertures, splits par document et transcriptions contrôlées | `documents.json`, `annotations.json` | Accord écrit avant scan; jeu synthétique si refus/retard |
| E2 Classification | MobileNetV3 sur image; GRU sur transcription E1; fusion des scores | Poids, code, `predictions.json` | E1 pour pages/transcriptions |
| E3 Détection | YOLOv8n, quatre classes; repli régression légère documenté | Poids, boîtes, métriques | E1 pour boîtes |
| E4 OCR | Découpe sur les boîtes; prétraitement; Tesseract/EasyOCR; normalisation | `extraction.json` | E3 pour boîtes |
| E5 Intégration | Point d’entrée unique, erreurs contrôlées, génération du CSV, application facultative | Pipeline exécutable, `catalogue.csv` | Contrats gelés; sorties E2/E3/E4 |
| E6 Évaluation | Constituer le test scellé de 15 %, publier le hash, évaluer à réception du mot de passe, auditer 30 erreurs, rapport | Hash, métriques, audit, rapport ≤5 pages | Split avant entraînement; test ouvert le 18 déc. |

Le GRU s’entraîne sur les transcriptions fournies par E1. À l’inférence, il reçoit le texte OCR d’E4. Cela autorise E2 à avancer avant la finalisation de l’OCR.

## Calendrier et preuves

| Date | Jalons | Preuve |
|---|---|---|
| 8 déc. — J1 | Équipes, dépôt, lettre d’accès, collecte lancée | Dépôt initial et lettre |
| 9 déc. — J2 | Contrats gelés; test scellé 15 % constitué avant entraînement | Contrat versionné et SHA-256 public |
| 10 déc. — J3 | 50 pages annotées, baseline CNN, corpus texte prêt | Tag `v0.1` |
| 11 déc. — J4 | Checkpoint 1 : démonstration end-to-end, même dégradée | Démo de 10 minutes |
| 12–13 déc. — J5–J6 | 150 annotations terminées, entraînement du détecteur | `annotations.json` contrôlé |
| 14 déc. — J7 | OCR branché; GRU entraîné; fusion des scores | `extraction.json` et scores |
| 15 déc. — J8 | Intégration et erreurs; CSV sur 50 pages | `catalogue.csv` reproductible |
| 16 déc. — J9 | Checkpoint 2 sur validation | Tag `v0.5` |
| 17 déc. — J10 | Corrections, tests, documentation | CI verte |
| 18 déc. — J11 | Ouverture du test scellé et évaluation finale | Métriques définitives |
| 19 déc. — J12 | Rapport, CHANGELOG, revue du dépôt | Rapport prêt |
| 20 déc. — J13 | Release `v1.0`, lien et livrables remis avant 23 h 59 | Dépôt distant + rapport + CSV |

## Ordre d’intégration

1. E1 et E6 fixent les données et le test; aucun réglage ne doit utiliser le test.
2. E5 implémente immédiatement le parcours complet avec classifieur/boîtes de repli.
3. E2/E3 remplacent progressivement les stubs par les modèles entraînés.
4. E4 applique l’OCR aux zones, pas à la page entière lorsque l’OCR est trop lent.
5. E5 gèle une commande unique et vérifie qu’elle produit un CSV non vide.
6. E6 n’ouvre le test qu’au jalon du 18 décembre; le rapport reprend exactement les chiffres du run journalisé.

## Décisions de repli prévues par le brief

- Accès aux archives refusé : jeu synthétique à cinq gabarits, défauts réalistes, provenance signalée dans le rapport.
- Annotations incomplètes au 13 décembre : réduire à 100 pages, déclarer la réduction et ne pas entraîner YOLO sur des boîtes incomplètes.
- YOLO ne converge pas au 15 décembre : repli par zones/gabarits et régression légère, documenté.
- OCR trop lent : réduire la résolution et OCRiser les zones.
- Une équipe en retard : livrer selon le schéma gelé en mode dégradé; les autres poursuivent.

## Critères de sortie

- Le dépôt se clone et l’installation est documentée.
- La commande du README traite un dossier et produit le CSV.
- Le rappel « mémoire » atteint 0,85, ou la limite est rapportée clairement avec les métriques réelles.
- Le GRU est entraîné et fusionné avec le CNN; la méthode est expliquée.
- Le détecteur atteint mAP@0,5 ≥0,40 ou le repli est justifié.
- Au moins 55 % de champs exacts sur 100 pages, mesurés sans ouvrir le test avant le 18 décembre.
- Rapport ≤5 pages, documentation, tests, CI, historique et tags présents.
- Aucun résultat annoncé sans journal de run correspondant.
