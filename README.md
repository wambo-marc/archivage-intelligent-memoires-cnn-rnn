# Archivage intelligent des mémoires — CNN + RNN

**Groupe 12 — Traitement d’images — participant unique**  
Dépôt public : [wambo-marc/archivage-intelligent-memoires-cnn-rnn](https://github.com/wambo-marc/archivage-intelligent-memoires-cnn-rnn)

Prototype qui repère les pages de mémoire, localise les zones de titre, auteurs, encadrants et année, lit les champs par OCR et produit un catalogue CSV. La version actuelle est évaluée uniquement sur des données synthétiques.

## Derniers résultats — 10 décembre 2026

Le [workflow hébergé #5](https://github.com/wambo-marc/archivage-intelligent-memoires-cnn-rnn/actions/runs/48535022986) a réussi après correction du rognage des titres et ajout d’un repli OCR pleine page pour les années absentes. Code évalué : [ccaec09](https://github.com/wambo-marc/archivage-intelligent-memoires-cnn-rnn/commit/ccaec09fe2337c6b02a2fc1c33346eba02742349); livrables : [f4d42b9](https://github.com/wambo-marc/archivage-intelligent-memoires-cnn-rnn/commit/f4d42b9757840fd0327bf90f2a774150e4563d19).

Le lot indépendant comporte 100 couvertures positives nouvelles et 400 champs attendus. Il n’a servi ni au train ni à la validation (graine 20261212).

| Mesure | Résultat |
| --- | ---: |
| Pages traitées sans erreur | 100/100 |
| Rappel / précision sur les couvertures positives | 100 % / 100 % |
| Champs exactement extraits | 377/400 (94,25 %) |
| Pages avec les quatre champs exacts | 79/100 (79 %) |
| mAP@0,5 des zones | 0,913 |
| AP@0,5 titre / auteurs / encadrants / année | 1,000 / 0,951 / 0,927 / 0,775 |
| Localisation | Régression sur 100/100 pages |

Les seuils du brief de 55 % d’exactitude des champs et 0,40 de mAP sont dépassés sur ce lot synthétique. Comme il ne contient que des couvertures, il ne mesure pas les faux positifs sur des pages de bruit. Ces chiffres ne prédisent pas les performances sur des scans réels.

MobileNetV3 et GRU : 5 époques chacun; régresseur : 100 époques; entraînement sur CPU avec 140 pages train et 30 validation. Les classifieurs ont atteint 100 % d’exactitude sur ces 30 pages de validation. Ruff et les 25 tests pytest ont réussi dans GitHub Actions.

- [Rapport PDF mis à jour (2 pages)](output/pdf/rapport-sprint-v0.1.pdf)
- [Métriques et métadonnées](results/sprint-v0.1/run_metadata.json)
- [Catalogue CSV des 100 pages](results/sprint-v0.1/field-evaluation/catalogue.csv)
- [Artefact du workflow #5](https://github.com/wambo-marc/archivage-intelligent-memoires-cnn-rnn/actions/runs/48535022986/artifacts/16400729301)
- [Release publique v0.1](https://github.com/wambo-marc/archivage-intelligent-memoires-cnn-rnn/releases/tag/v0.1) (première mesure, avant le correctif OCR)

## Jeux de données et test scellé

Le jeu principal compte 200 pages synthétiques : 140 train, 30 validation et 30 test scellé (22 mémoires, 8 pages bruit). Le test principal n’a pas été ouvert; l’évaluation est prévue après le 18 décembre 2026. Le lot de 100 couvertures est distinct et ne le remplace pas. Aucun document réel, nom réel, mot de passe ou archive du test n’est publié.

## Installer et lancer

Python 3.12 et Tesseract avec les langues fra et eng sont nécessaires.

~~~powershell
py -3.12 -m venv .venv
..venvScriptsActivate.ps1
python -m pip install -r requirements.txt
~~~

Exemples depuis la racine :

~~~powershell
python -m archivage train --data data/synthetic --models models --epochs 5 --zone-epochs 100
python -m archivage run --input data/synthetic/images --output outputs/run --models models --source-type synthetic
~~~

Pour les commandes de génération, d’évaluation, de scellement et les règles de gouvernance, voir [le rapport d’étape](docs/rapport-brouillon.md), [la checklist des jalons](docs/checklist-publication.md) et [le plan global](docs/plan-global.md).

## Jalons

- [x] v0.1 publié le 10 décembre 2026.
- [ ] v0.5 le 16 décembre 2026.
- [ ] v1.0 au plus tard le 20 décembre 2026 à 23 h 59 (heure de Paris), après mesure autorisée du test principal.# Archivage intelligent des mémoires — CNN + RNN

**Groupe 12 — Traitement d’images — participant unique**  
Dépôt public : [wambo-marc/archivage-intelligent-memoires-cnn-rnn](https://github.com/wambo-marc/archivage-intelligent-memoires-cnn-rnn)

Prototype qui repère les pages de mémoire, localise les zones de titre, auteurs, encadrants et année, lit les champs par OCR et produit un catalogue CSV. La version actuelle est évaluée uniquement sur des données synthétiques.

## Derniers résultats — 10 décembre 2026

Le [workflow hébergé #5](https://github.com/wambo-marc/archivage-intelligent-memoires-cnn-rnn/actions/runs/48535022986) a réussi après correction du rognage des titres et ajout d’un repli OCR pleine page pour les années absentes. Code évalué : [ccaec09](https://github.com/wambo-marc/archivage-intelligent-memoires-cnn-rnn/commit/ccaec09fe2337c6b02a2fc1c33346eba02742349); livrables : [f4d42b9](https://github.com/wambo-marc/archivage-intelligent-memoires-cnn-rnn/commit/f4d42b9757840fd0327bf90f2a774150e4563d19).

Le lot indépendant comporte 100 couvertures positives nouvelles et 400 champs attendus. Il n’a servi ni au train ni à la validation (graine 20261212).

| Mesure | Résultat |
| --- | ---: |
| Pages traitées sans erreur | 100/100 |
| Rappel / précision sur les couvertures positives | 100 % / 100 % |
| Champs exactement extraits | 377/400 (94,25 %) |
| Pages avec les quatre champs exacts | 79/100 (79 %) |
| mAP@0,5 des zones | 0,913 |
| AP@0,5 titre / auteurs / encadrants / année | 1,000 / 0,951 / 0,927 / 0,775 |
| Localisation | Régression sur 100/100 pages |

Les seuils du brief de 55 % d’exactitude des champs et 0,40 de mAP sont dépassés sur ce lot synthétique. Comme il ne contient que des couvertures, il ne mesure pas les faux positifs sur des pages de bruit. Ces chiffres ne prédisent pas les performances sur des scans réels.

MobileNetV3 et GRU : 5 époques chacun; régresseur : 100 époques; entraînement sur CPU avec 140 pages train et 30 validation. Les classifieurs ont atteint 100 % d’exactitude sur ces 30 pages de validation. Ruff et les 25 tests pytest ont réussi dans GitHub Actions.

- [Rapport PDF mis à jour (2 pages)](output/pdf/rapport-sprint-v0.1.pdf)
- [Métriques et métadonnées](results/sprint-v0.1/run_metadata.json)
- [Catalogue CSV des 100 pages](results/sprint-v0.1/field-evaluation/catalogue.csv)
- [Artefact du workflow #5](https://github.com/wambo-marc/archivage-intelligent-memoires-cnn-rnn/actions/runs/48535022986/artifacts/16400729301)
- [Release publique v0.1](https://github.com/wambo-marc/archivage-intelligent-memoires-cnn-rnn/releases/tag/v0.1) (première mesure, avant le correctif OCR)

## Jeux de données et test scellé

Le jeu principal compte 200 pages synthétiques : 140 train, 30 validation et 30 test scellé (22 mémoires, 8 pages bruit). Le test principal n’a pas été ouvert; l’évaluation est prévue après le 18 décembre 2026. Le lot de 100 couvertures est distinct et ne le remplace pas. Aucun document réel, nom réel, mot de passe ou archive du test n’est publié.

## Installer et lancer

Python 3.12 et Tesseract avec les langues fra et eng sont nécessaires.

~~~powershell
py -3.12 -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt
~~~

Exemples depuis la racine :

~~~powershell
python -m archivage train --data data/synthetic --models models --epochs 5 --zone-epochs 100
python -m archivage run --input data/synthetic/images --output outputs/run --models models --source-type synthetic
~~~

Pour les commandes de génération, d’évaluation, de scellement et les règles de gouvernance, voir [le rapport d’étape](docs/rapport-brouillon.md), [la checklist des jalons](docs/checklist-publication.md) et [le plan global](docs/plan-global.md).

## Jalons

- [x] v0.1 publié le 10 décembre 2026.
- [ ] v0.5 le 16 décembre 2026.
- [ ] v1.0 au plus tard le 20 décembre 2026 à 23 h 59 (heure de Paris), après mesure autorisée du test principal.
