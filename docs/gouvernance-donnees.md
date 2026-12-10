# Gouvernance des données

## Avant toute collecte réelle

Le brief exige une demande d’accès d’une page cosignée par l’enseignante et adressée au chef de département. Aucune archive ne doit être scannée avant accord écrit. Le dépôt Git ne doit contenir ni PDF source ni pages nominatives.

### Trame de demande à faire valider

**Objet :** demande d’accès pédagogique à des pages de garde de mémoires.

Nous sollicitons l’accès à environ 150 pages de garde et 50 pages de documents bruit, exclusivement pour le projet pédagogique d’archivage intelligent du Master 1 SDIA. Les documents seront utilisés pour constituer un jeu de données et évaluer un pipeline d’extraction. Les PDF d’origine et images nominatives seront conservés hors du dépôt Git, accessibles uniquement aux membres autorisés du groupe, pendant la durée nécessaire au projet. Nous nous engageons à ne pas diffuser les documents ni les données personnelles extraites. En l’absence d’accord écrit, aucune numérisation ne sera réalisée; le groupe utilisera un jeu synthétique clairement identifié dans le rapport.

**Signatures :** représentante de l’équipe pédagogique; représentante du groupe; date.

Cette trame est un brouillon de travail à faire relire et cosigner. Elle n’a pas été envoyée.

## Conservation et accès

- Stocker les PDF originaux, scans, annotations nominatives et test scellé hors Git, sur un emplacement contrôlé par l’équipe.
- Ne pousser dans Git que les schémas, code, documentation, empreintes publiques autorisées et données synthétiques sans identité réelle.
- Utiliser des identifiants internes aléatoires; ne pas intégrer le nom d’un étudiant, d’un auteur ou d’un encadrant dans les chemins publics.
- Restreindre le mot de passe du test scellé à l’enseignante; ne jamais le committer ni l’envoyer dans un journal.
- L’archive est un ZIP compressé dans une enveloppe AES-256-GCM; la clé dérive du mot de passe via PBKDF2-HMAC-SHA256 (600 000 itérations). Le salt et le nonce sont aléatoires et authentifiés; seul le SHA-256 de l’enveloppe est public.
- Vérifier `.gitignore` avant chaque commit et inspecter les fichiers staged.
- Écrire dans le rapport si les données sont réelles autorisées ou synthétiques; ne pas présenter le synthétique comme archive départementale.
