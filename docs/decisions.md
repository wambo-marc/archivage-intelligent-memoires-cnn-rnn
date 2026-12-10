# Points de décision avant la livraison

## Jeu synthétique et confidentialité

Aucun accord écrit de collecte d’archives n’est fourni dans l’espace de travail. Le dépôt prévoit donc le repli synthétique explicitement autorisé par le brief. Les noms sont fictifs et les enregistrements portent `source_type: synthetic`. Les images de test sont écrites uniquement dans une enveloppe AES-256-GCM autour d’un ZIP compressé (PBKDF2-HMAC-SHA256, 600 000 itérations). Les pages test en clair, le mot de passe et les sorties nominatives ne doivent pas être commités.

## Taille du test et critère des 100 pages

Le jeu demandé contient 200 pages. Le protocole de scellement à 15 % produit 30 pages de test, dont environ 22 pages mémoire. Le barème demande par ailleurs 55 % de champs exacts « sur 100 pages ». Pour résoudre ce point, le dépôt ajoute un second lot scellé de 100 couvertures synthétiques, jamais utilisé pour l’entraînement ni la validation. Il permet de calculer les exactitudes de champs sur 100 pages, sans changer la taille du jeu principal ni son test de 15 %. Ce lot utilise des titres et noms synthétiques distincts des pools du jeu principal et reprend les positions des champs sur la page. Son renderer bitmap JavaScript est différent de celui du jeu principal; ce changement et le caractère synthétique limitent toute conclusion de généralisation, et ne remplacent pas une mesure sur archives réelles.

## Localisation

La voie de repli conforme au sprint est le régresseur de boîtes léger; la CI et les métriques signaleront explicitement `localization_mode`. Une sortie à zones fixes est une démonstration dégradée et ne doit pas être présentée comme le régresseur entraîné.

## Mesures finales

Aucun résultat final n’est inscrit dans le rapport avant l’entraînement et l’ouverture autorisée du test. Le SHA-256 public identifie l’archive sans révéler son contenu. Les résultats synthétiques seront étiquetés comme tels.

## Exécution locale

Le runtime Python et Git sont présents sur disque, mais le terminal de cette session refuse de les démarrer. La génération et les contrôles de fichiers ont été réalisés dans le runtime JavaScript intégré; le déchiffrement des archives y a été vérifié. Cette vérification ne remplace pas l’exécution de pytest, Ruff, l’entraînement PyTorch, le pipeline OCR ni la CI. Aucun poids, score modèle ou catalogue de test n’est produit sans ces commandes.
