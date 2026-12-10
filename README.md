# Archivage intelligent des mémoires — CNN + RNN

Base commune du projet de classe (sprint du 8 au 20 décembre 2026). Le système ingère un dossier de documents, distingue les mémoires des documents bruit, localise les quatre zones de la page de garde, extrait leur texte et produit un catalogue CSV.

**Groupe 12 — Traitement d’images — participant unique.**

## Objectifs de livraison

- Un point d’entrée reproductible qui produit `catalogue.csv`.
- Classification d’image MobileNetV3 et classification du texte OCR par GRU, avec fusion des scores.
- Localisation des zones par YOLOv8n ou repli documenté.
- OCR des zones et normalisation du titre, des auteurs, des encadrants et de l’année.
- Jeu de données, évaluation scellée, documentation, tests/CI et rapport de cinq pages maximum.
- Dépôt GitHub versionné : `v0.1` (10 déc.), `v0.5` (16 déc.), `v1.0` (20 déc.).

## Règles de données

Aucun scan d’archive sans accord écrit. Si l’accès n’est pas accordé à temps, employer le jeu synthétique et le signaler comme tel. Les scans, transcriptions nominatives, mots de passe et archives de test scellées restent hors du dépôt Git. Les poids entraînés par le projet sont à inclure au dépôt s’ils restent sous la limite GitHub; les poids préentraînés téléchargés et les fichiers de cache restent hors Git. Les schémas de `schemas/` définissent les échanges entre équipes.

## État au 10 décembre 2026 — J3

Le dépôt contient les contrats, les modules du pipeline, le générateur, les scripts d’entraînement/évaluation et le jeu synthétique de 200 pages : 170 pages publiques train/validation et 30 pages dans le test scellé. Un second jeu indépendant de 100 couvertures inédites est scellé pour mesurer l’extraction sur 100 pages. Ses images sont des PNG générés avec le renderer bitmap intégré à cette session; la commande Python de régénération produit des JPEG avec les mêmes champs et gabarits. Les deux jeux sont explicitement synthétiques; aucun accord d’annotation humaine n’est revendiqué. Les tests, l’entraînement, les métriques et le rapport final ne sont pas encore vérifiés/exécutés; aucun score n’est annoncé.

Dans cette session, les images et archives ont été produites par un renderer JavaScript intégré, puis leur ZIP et leur enveloppe AES-GCM ont été vérifiés dans ce runtime. Le générateur Python du dépôt reste la voie de régénération recommandée après installation des dépendances.

## Navigation

- [Plan global](docs/plan-global.md)
- [Contrat de données](docs/contrat-donnees.md)
- [Gouvernance des données](docs/gouvernance-donnees.md)
- [Rapport technique en brouillon](docs/rapport-brouillon.md)
- Schémas JSON : `schemas/`
- Pipeline : `archivage/`

## Générer le jeu indépendant des champs

```powershell
python -m archivage generate-field-eval --root data/field_eval --hash docs/field_eval_archive.sha256
```

Cette commande crée 100 couvertures synthétiques supplémentaires et les écrit uniquement dans une seconde archive AES-256-GCM. Elles ne figurent pas dans les manifestes accessibles à l’entraînement. Utiliser un mot de passe distinct et ne l’enregistrer ni dans Git ni dans le rapport. Ce jeu mesure les champs sur 100 pages inédites, avec titres et noms réservés au lot d’évaluation, rendues par les mêmes gabarits; il ne remplace pas l’évaluation sur des archives réelles.

Chaque génération remplace son archive et son SHA-256 par une nouvelle enveloppe à salt/nonce aléatoires. Si tu régénères un jeu, garde le nouveau mot de passe et remplace le hash publié; l’ancien mot de passe ne déchiffre plus la nouvelle archive.

## Installer

Utiliser Python 3.12, puis installer les dépendances épinglées :

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Tesseract est un programme système séparé de la dépendance Python `pytesseract`. Installer le binaire Tesseract avec les données de langue française et vérifier que `tesseract` est accessible dans le PATH.

## Sceller un jeu réel autorisé

Après accord écrit, préparer documents.json et annotations.json sous data/raw. La commande ci-dessous chiffre le split test, vérifie l’archive, publie son hash dans docs/test_archive.sha256 et retire les lignes test des manifestes d’entraînement. Garder les images sources sous data/raw, hors Git et sous accès contrôlé. Le mot de passe n’est pas stocké.

- Sceller : python -m archivage seal-test --data data/raw --archive data/sealed/test_set.aes.zip --hash docs/test_archive.sha256

## Générer un jeu synthétique

```powershell
python -m archivage generate-synthetic --root data/synthetic --count 200 --memory-count 150
```

Le script demande un mot de passe et chiffre immédiatement les pages/annotations du test scellé dans une enveloppe AES-256-GCM autour d’un ZIP compressé (PBKDF2-HMAC-SHA256, 600 000 itérations; salt et nonce aléatoires). Les 30 pages de test (15 % de 200) sont stratifiées par type et année; le SHA-256 public est écrit dans `docs/test_archive.sha256`. Remettre le mot de passe à l’enseignante par le canal prévu; ne pas le committer. Les images de test ne sont jamais écrites en clair dans `data/synthetic/images/`.

## Lancer le pipeline

```powershell
python -m archivage run --input data/synthetic/images --output outputs/run --models models --source-type synthetic
```

Si aucun poids entraîné n’existe, le pipeline indique dans ses logs qu’il utilise les replis heuristiques et des zones fixes. Le CSV reste alors un résultat de démonstration, pas une évaluation des modèles exigés.

## Entraîner et évaluer

Commandes :

- Générer : python -m archivage generate-synthetic --root data/synthetic --count 200 --memory-count 150
- Entraîner : python -m archivage train --data data/synthetic --models models --epochs 5
- Inférer : python -m archivage run --input data/synthetic/images --output outputs/run --models models --source-type synthetic
- Évaluer : python -m archivage evaluate --archive data/synthetic/sealed/test_set.aes.zip --output outputs/evaluation --models models
- Mesurer les champs sur 100 pages : python -m archivage evaluate --archive data/field_eval/sealed/field_eval_100.aes.zip --output outputs/evaluation-fields --models models

L’entraînement ne lit que les splits train/validation; il refuse un manifeste contenant des lignes de test. L’évaluation demande le mot de passe, déchiffre le test dans un dossier temporaire, calcule le rappel mémoire, l’exactitude par champ et par page, et la mAP@0,5, puis supprime les images, textes OCR et prédictions temporaires. L’audit exporté n’inclut pas le texte des champs. Le jeu principal de 200 pages garde son test scellé de 30 pages; le lot indépendant de 100 couvertures sert au seuil d’extraction demandé. Les deux jeux sont marqués synthétiques et leurs résultats ne représentent pas des scans réels.

Le mode sans poids produit une démonstration heuristique; ses métriques ne prouvent pas les seuils exigés. Pour les tests locaux : python -m pytest. La CI lance également Ruff.

## Vérification et mesures en une commande

Après installation des dépendances et présence des deux mots de passe communiqués séparément, lancer PowerShell depuis la racine du dépôt :

```powershell
.\scripts\run_validation.ps1 -Epochs 5 -PythonExe .\.venv\Scripts\python.exe
```

Par défaut, le script lance pytest, Ruff, l’entraînement MobileNetV3/GRU/régression puis l’évaluation des 100 couvertures. Le test principal de 30 pages demeure scellé jusqu’au 18 décembre; ne pas le déchiffrer avant cette date. À partir du 18 décembre, l’inclure explicitement :

```powershell
.\scripts\run_validation.ps1 -Epochs 5 -IncludeSealedTest
```

Le script demande les mots de passe au moment des évaluations. Le CSV et les métriques du lot de 100 pages sont écrits sous `outputs/evaluation-fields/`; les résultats du test principal sont ajoutés sous `outputs/evaluation-main/` après son ouverture autorisée. Ces sorties sont ignorées par Git par défaut; le rapport final doit reprendre les valeurs mesurées après inspection.
