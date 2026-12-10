# Journal de projet

Une entrée par journée. Consigner les décisions, les commandes exécutées, les résultats réels et les blocages; ne pas écrire d’identifiants personnels ni de mots de passe dans ce journal.

## Format quotidien

### YYYY-MM-DD — Jx

- Équipe / responsable :
- Objectif :
- Travail terminé :
- Commande ou commit permettant de reproduire :
- Résultat mesuré :
- Blocage :
- Décision / responsable / échéance :
- Prochain jalon :

## 10 décembre 2026 — J3

- Équipe : Groupe 12 — Traitement d’images — participant unique.
- Objectif : stabiliser les contrats et préparer les données synthétiques scellées.
- Travail terminé : 200 pages (150 couvertures, 50 bruit), 170 pages train/validation publiques, 30 test chiffrées (22 mémoires, 8 bruit), 150 couvertures annotées synthétiquement et un lot séparé de 100 couvertures pour l’extraction.
- Provenance : les 200 pages principales ont été rendues en JavaScript/Sharp; les 100 pages indépendantes sont des PNG produits par le renderer bitmap JavaScript intégré. Aucune archive réelle, personne ou autorisation d’accès n’a été utilisée. L’accord inter-annotateurs humain est déclaré non applicable, jamais revendiqué.
- Contrôles effectués : les 200 images JPEG principales et manifestes ont été contrôlés lors de la génération; les 100 pages indépendantes sont des PNG 1000×1414, chacune avec CRC et flux raster valides. Les 100 titres, auteurs et encadrants du lot indépendant sont distincts. Les deux SHA-256 correspondent aux archives; le lot indépendant se déchiffre avec son mot de passe et rejette un mot de passe erroné. Le test principal n’a pas été déchiffré.
- SHA-256 test principal : `4e7b5a33e482c9e9483f9ec9c64fa638a402bdaaf62313c347d7941ad01d60a3`.
- SHA-256 lot indépendant de 100 pages : `834d8869df84350deb9e24ad9df60a79312284ed05a6b8b328918ba57cabcf55`.
- Limites : Windows Defender bloque l’exécution de Python et Git fournis à cette session comme logiciel potentiellement indésirable; aucun contournement n’a été tenté. pytest/Ruff, entraînement, métriques et catalogue ne sont donc pas exécutés. Le rapport PDF final reste à produire. Le test principal demeure scellé jusqu’au 18 décembre.
- Dépôt : dépôt public GitHub créé le 10 décembre : https://github.com/wambo-marc/archivage-intelligent-memoires-cnn-rnn. Les README, documentation de base, code et 170 pages train/validation sont publiés. Les tests, le rapport final et le tag distant v0.1 restent à produire.
- Script : `scripts/run_validation.ps1` accepte maintenant `-PythonExe`; l’évaluation du test principal exige le commutateur `-IncludeSealedTest` et refuse l’ouverture avant le 18 décembre.
- Échec d’exécution constaté : Defender bloque Python et Git dans cette session; le premier test n’a pas démarré et aucun contournement n’a été tenté.
- Prochain jalon : utiliser un interpréteur Python que Windows autorise, exécuter le mode dégradé et l’évaluation indépendante de 100 pages, puis enregistrer les résultats réels et préparer le tag v0.1 sans ouvrir le test principal avant le 18 décembre.

## Checkpoints exigés

### 11 décembre — Checkpoint 1
Démontrer le pipeline de bout en bout sur au moins un dossier, y compris en mode dégradé si les poids ne sont pas prêts.

### 16 décembre — Checkpoint 2
Démontrer le système complet sur le jeu de validation; publier le tag v0.5.

### 18 décembre — Test scellé
Noter l’identité du run, la révision Git, les métriques finales et l’empreinte du jeu test. Ne pas réentraîner après observation du test sans le signaler.
