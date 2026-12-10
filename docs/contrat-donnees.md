# Contrat de données — gel J2

Tous les chemins d’images sont relatifs au répertoire de données, avec séparateur `/`. Les coordonnées sont normalisées entre 0 et 1 sous la forme `[x_min, y_min, x_max, y_max]`, rapportées à la largeur et à la hauteur de l’image. Les identifiants de document sont stables et uniques; un même document ne peut apparaître dans plusieurs splits.

Les objets ci-dessous sont des exemples de structure, pas des résultats ou annotations déjà collectés.

## 1. documents.json — E1 → toutes les équipes

Tableau d’objets validé par `schemas/documents.schema.json`.

```json
[
  {
    "doc_id": "S04_M_2019_012",
    "path": "images/S04_M_2019_012.jpg",
    "split": "train",
    "type_reel": "memoire",
    "source_type": "archive_autorisee"
  }
]
```

Valeurs de `split`: `train`, `validation`, `test`. Valeurs de `type_reel`: `memoire`, `autre`. `source_type` vaut `archive_autorisee`, `public` ou `synthetic`.

## 2. annotations.json — E1 → E2/E3

Un objet par document annoté. Les zones de la page de garde utilisent exactement les labels `titre`, `auteurs`, `encadrants`, `annee`. Les pages bruit peuvent avoir une liste vide.

```json
[
  {
    "doc_id": "S04_M_2019_012",
    "boxes": [
      {"label": "titre", "bbox": [0.18, 0.24, 0.82, 0.42]},
      {"label": "auteurs", "bbox": [0.24, 0.55, 0.76, 0.67]},
      {"label": "encadrants", "bbox": [0.20, 0.70, 0.80, 0.82]},
      {"label": "annee", "bbox": [0.38, 0.88, 0.62, 0.96]}
    ],
    "transcription": "Exemple de transcription contrôlée",
    "fields": {"titre": "Exemple de titre", "auteurs": ["Nom fictif"], "encadrants": ["Dr. Exemple"], "annee": 2019}
  }
]
```

La transcription est lue/contrôlée par E1 et sert à l’entraînement du GRU. Elle ne doit pas être remplacée par la sortie OCR à l’entraînement.

## 3. predictions.json — E2/E3 → E4/E5

Une entrée par document traité. `score_texte` peut être nul si l’inférence GRU n’est pas disponible; `score_memoire` est le score final utilisé pour décider la classe; `mode` indique si les prédictions viennent des modèles ou du repli.

```json
[
  {
    "doc_id": "S04_M_2019_012",
    "score_cnn": 0.91,
    "score_texte": 0.87,
    "score_memoire": 0.89,
    "localization_mode": "regression",
    "boxes": [
      {"label": "titre", "bbox": [0.18, 0.24, 0.82, 0.42], "score": 0.82}
    ],
    "mode": "fused"
  }
]
```

Valeurs de `mode`: `fused`, `image_only`, `text_only`, `heuristic`.
Valeurs de `localization_mode`: `yolo`, `regression`, `fixed`, `not_applicable`. Cette seconde valeur trace la source réelle des boîtes et distingue les modèles appris des zones fixes.

## 4. extraction.json — E4 → E5

```json
[
  {
    "doc_id": "S04_M_2019_012",
    "titre": "Exemple de titre",
    "auteurs": ["Nom fictif"],
    "encadrants": ["Dr. Exemple"],
    "annee": 2019,
    "confiance": 0.78
  }
]
```

Les tableaux `auteurs` et `encadrants` sont vides si aucune valeur fiable n’est extraite. `annee` vaut `null` si elle est inconnue. La confiance globale est un nombre entre 0 et 1.

## 5. catalogue.csv — E5 → département

Encodage UTF-8, séparateur virgule, en-tête obligatoire, une ligne par document. Colonnes gelées :

`doc_id,type_predit,titre,auteurs,encadrants,annee,confiance,source_type`

Les listes d’auteurs/encadrants sont sérialisées en JSON dans la cellule CSV pour éviter les séparateurs ambigus. Les chemins locaux, labels réels et noms de fichiers ne figurent pas dans le catalogue final.

## Règles de version

Tout changement de champ après J2 exige l’accord écrit des équipes qui consomment le fichier, puis une mise à jour coordonnée du schéma, des exemples et de la documentation. Les fichiers d’échange sont en UTF-8. Les validations doivent signaler les identifiants dupliqués, chemins absents, coordonnées hors bornes, classes inconnues et doublons d’un document entre splits. Les fichiers d’annotations du test sont conservés dans l’archive chiffrée jusqu’au 18 décembre.
