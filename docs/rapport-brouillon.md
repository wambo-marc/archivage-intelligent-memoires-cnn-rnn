# Rapport d’étape — archivage intelligent des mémoires

**Mesures mises à jour après le correctif OCR — 10 décembre 2026**  
**Groupe 12 — Traitement d’images — participant unique.**  
**Dépôt public : https://github.com/wambo-marc/archivage-intelligent-memoires-cnn-rnn**  
**Rapport PDF : [rapport-sprint-v0.1.pdf](../output/pdf/rapport-sprint-v0.1.pdf)**

## 1. Objectif et périmètre

Le prototype repère les pages de mémoire, localise les champs d’une couverture, en lit le texte et produit un catalogue CSV. Les mesures présentées ici portent sur des données synthétiques. Elles ne permettent pas de conclure sur des archives universitaires réelles.

## 2. Données et gouvernance

Le jeu principal contient 200 pages synthétiques : 140 train, 30 validation et 30 test scellé. Le test comprend 22 couvertures et 8 pages de bruit; il n’a pas été ouvert pour cette version. Le lot indépendant contient 100 nouvelles couvertures positives et 400 champs attendus. Il n’a servi ni au train ni à la validation. Aucun scan réel ni nom réel n’a été utilisé; les résultats et annotations sont synthétiques.

## 3. Méthode et exécution

MobileNetV3-Small et un GRU bidirectionnel classent les images et les transcriptions OCR; leurs scores sont fusionnés à l’inférence. Un régresseur localise les zones titre, auteurs, encadrants et année. Tesseract lit les zones en français et en anglais. Après la première mesure, les titres longs ont été adaptés à la largeur de leur zone et les lignes de titre regroupées; un repli sur l’OCR pleine page a été ajouté pour les années absentes.

Le [workflow hébergé #5](https://github.com/wambo-marc/archivage-intelligent-memoires-cnn-rnn/actions/runs/48535022986) a évalué le correctif du code [ccaec09](https://github.com/wambo-marc/archivage-intelligent-memoires-cnn-rnn/commit/ccaec09fe2337c6b02a2fc1c33346eba02742349). Les livrables sont archivés au commit [f4d42b9](https://github.com/wambo-marc/archivage-intelligent-memoires-cnn-rnn/commit/f4d42b9757840fd0327bf90f2a774150e4563d19). MobileNetV3 et le GRU ont été entraînés 5 époques chacun; le régresseur, 100 époques. L’entraînement sur CPU a utilisé 140 pages train et 30 validation. Les deux classifieurs ont atteint 100 % d’exactitude sur les 30 pages de validation. Ruff et les 25 tests pytest ont réussi.

## 4. Résultats mesurés

| Mesure sur les 100 couvertures indépendantes | Résultat |
| --- | ---: |
| Pages traitées sans erreur | 100/100 |
| Rappel / précision mémoire | 100 % / 100 % |
| Champs exactement extraits | 377/400 (94,25 %) |
| Pages avec les quatre champs exacts | 79/100 (79 %) |
| mAP@0,5 des quatre zones | 0,9132309 |
| Localisation utilisée | Régression sur 100/100 pages |

AP@0,5 par zone : titre 1,000; auteurs 0,951; encadrants 0,927; année 0,775.

Le correctif a fait passer l’extraction exacte de 294/400 (73,5 %) à 377/400 (94,25 %), et le nombre de couvertures avec quatre champs exacts de 0/100 à 79/100. Il reste 23 champs erronés sur 400; 21 pages ont au moins un champ incorrect. Les seuils du brief — 55 % d’exactitude des champs et mAP de 0,40 — sont dépassés sur ce lot.

Le lot ne contient que des couvertures positives : le rappel et la précision indiqués ne mesurent pas les faux positifs sur les pages de bruit. Les résultats ne prédisent pas les performances sur des scans réels. Les scores de validation portent sur 30 pages synthétiques seulement.

## 5. Livrables, limites et suite

- [Rapport PDF actualisé (2 pages)](../output/pdf/rapport-sprint-v0.1.pdf)
- [Métadonnées et métriques](../results/sprint-v0.1/run_metadata.json)
- [Catalogue des 100 pages](../results/sprint-v0.1/field-evaluation/catalogue.csv)
- [Artefact du workflow #5](https://github.com/wambo-marc/archivage-intelligent-memoires-cnn-rnn/actions/runs/48535022986/artifacts/16400729301)
- [Release publique v0.1](https://github.com/wambo-marc/archivage-intelligent-memoires-cnn-rnn/releases/tag/v0.1), qui conserve la première mesure avant correctif OCR.

Le test principal de 30 pages reste scellé jusqu’au 18 décembre 2026; aucune de ses métriques n’est revendiquée ici. Une évaluation de ce test après la date prévue et une validation sur des documents réels autorisés restent nécessaires. Le corpus indépendant de 100 pages est synthétique et positif uniquement.
