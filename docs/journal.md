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

## 8 décembre 2026 — J1 (bilan rétrospectif, consigné le 10 décembre)

- Équipe : Groupe 12 — Traitement d’images — participant unique.
- État vérifié le 10 décembre : le dépôt public existe et identifie le groupe et le participant unique; la date de création du dépôt n’est pas établie ici.
- Accès aux archives : le journal et le dépôt ne fournissent pas de preuve d’une demande d’accès signée et envoyée. Ne pas prétendre qu’elle l’a été. Aucun scan réel n’a été utilisé; le projet s’appuie sur des données synthétiques. Si une demande a été envoyée séparément, en consigner la date et la preuve.
- Données : le jeu synthétique a été constitué et publié plus tard dans le sprint; aucune preuve disponible ne permet de dater son lancement au 8 décembre.

## 9 décembre 2026 — J2 (bilan rétrospectif, consigné le 10 décembre)

- Contrats et schémas JSON : ils sont présents dans le dépôt public, mais les preuves consultées ne permettent pas d’affirmer qu’ils étaient gelés le 9 décembre.
- Jeu scellé : le test principal de 30 pages et son empreinte SHA-256 sont documentés dans le dépôt au 10 décembre. La date de constitution au 9 décembre n’est pas confirmée par les éléments consultés.
- Écart de calendrier : le dépôt, les données synthétiques et le test scellé sont vérifiables maintenant, mais les étapes J1–J2 ne sont pas antidatées. Le recours aux données synthétiques est consigné; aucun refus d’accès aux archives n’est affirmé faute de preuve.



## 10 décembre 2026 — J3

- Équipe : Groupe 12 — Traitement d’images — participant unique.
- Objectif : stabiliser le pipeline, établir une mesure indépendante et publier le sprint.
- Données : 200 pages synthétiques principales (140 train, 30 validation, 30 test scellé dont 22 couvertures et 8 pages bruit); lot indépendant de 100 couvertures positives, jamais utilisé au train ni à la validation.
- Gouvernance : aucun scan réel ni nom réel utilisé. Le test principal n’a pas été déchiffré; son SHA-256 est 4e7b5a33e482c9e9483f9ec9c64fa638a402bdaaf62313c347d7941ad01d60a3. Le corpus indépendant contient seulement des couvertures et ne permet donc pas de mesurer les faux positifs sur les pages bruit.
- Limite du premier essai local : Windows Defender a bloqué Python et Git fournis à cette session. Aucun contournement n’a été tenté. Cette limite n’a pas empêché l’exécution ultérieure sur les runners hébergés GitHub Actions.
- Correctif : après la première mesure, les titres longs ont été adaptés à la largeur de la zone OCR, les lignes de titre regroupées et un repli OCR pleine page ajouté pour les années absentes. Code évalué : [ccaec09](https://github.com/wambo-marc/archivage-intelligent-memoires-cnn-rnn/commit/ccaec09fe2337c6b02a2fc1c33346eba02742349).
- Exécution hébergée : le [workflow #5](https://github.com/wambo-marc/archivage-intelligent-memoires-cnn-rnn/actions/runs/48535022986) a réussi; 100/100 pages traitées sans erreur. Ruff et les 25 tests pytest ont réussi. MobileNetV3 et GRU : 5 époques chacun; régresseur : 100 époques; CPU; 140 pages train et 30 validation.
- Résultats du lot indépendant : 377/400 champs exacts (94,25 %); 79/100 couvertures avec quatre champs exacts; mAP@0,5 de 0,9132309. AP@0,5 : titre 1,000, auteurs 0,950729, encadrants 0,927472, année 0,774723. Ces mesures synthétiques ne prédisent pas les performances sur des scans réels.
- Empreinte du lot indépendant utilisé par le run : SHA-256 8b06948e53cb62b657661093572d920da1736de215a5b59be74b0ba23f6a190d. Les résultats, poids, CSV et rapport sont archivés au commit [f4d42b9](https://github.com/wambo-marc/archivage-intelligent-memoires-cnn-rnn/commit/f4d42b9757840fd0327bf90f2a774150e4563d19) et dans l’[artefact du workflow #5](https://github.com/wambo-marc/archivage-intelligent-memoires-cnn-rnn/actions/runs/48535022986/artifacts/16400729301).
- Publication : le dépôt public est https://github.com/wambo-marc/archivage-intelligent-memoires-cnn-rnn. La release v0.1 et son tag gardent la mesure initiale d’avant correctif; le README et le rapport distinguent cette baseline des derniers résultats.
- Rapport : la version actualisée est générée en PDF de deux pages, sous la limite de cinq. Les aperçus PNG sont joints à l’artefact. La confirmation visuelle reçue auparavant portait sur le PDF initial; il reste à vérifier visuellement cette version actualisée.
- Documentation : la [PR #2](https://github.com/wambo-marc/archivage-intelligent-memoires-cnn-rnn/pull/2) a passé la CI (job quality), puis a été fusionnée sur main dans le commit ec37890. Le README, le rapport, la checklist et le journal sont alignés sur les résultats du workflow #5.
- Jalons : les jalons GitHub [v0.5 — 16 décembre](https://github.com/wambo-marc/archivage-intelligent-memoires-cnn-rnn/milestone/1) et [v1.0 — 20 décembre](https://github.com/wambo-marc/archivage-intelligent-memoires-cnn-rnn/milestone/2) sont créés. Leurs tags et releases restent à publier à ces jalons.
- Prochain jalon : garder le test principal scellé jusqu’au 18 décembre 2026, puis suivre les consignes du cours pour l’évaluer séparément. Publier v0.5 le 16 décembre et v1.0 au plus tard le 20 décembre à 23 h 59, heure de Paris, après vérification du rapport et des artefacts.

## Checkpoints exigés

### 11 décembre — Checkpoint 1

Démontrer le pipeline de bout en bout sur au moins un dossier, y compris en mode dégradé si les poids ne sont pas prêts.

### 16 décembre — Checkpoint 2

Démontrer le système complet sur le jeu de validation; publier le tag v0.5.

### 18 décembre — Test scellé

Noter l’identité du run, la révision Git, les métriques finales et l’empreinte du jeu test. Ne pas réentraîner après observation du test sans le signaler.
