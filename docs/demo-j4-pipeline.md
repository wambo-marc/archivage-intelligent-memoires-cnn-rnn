# Démonstration J4 — pipeline de bout en bout (10 minutes)

## Objectif

Montrer qu’un dossier de pages synthétiques traverse le pipeline et produit un catalogue.csv, sans ouvrir le test principal scellé. Le jeu de démonstration vient des pages publiques train/validation. Aucun scan réel ni nom réel n’est utilisé.

## Préparation

À la racine du dépôt, vérifier que Python 3.12, les dépendances de requirements.txt et Tesseract (langues fra et eng) sont installés. Vérifier que les poids attendus sont présents dans models/.

Préparer dix pages publiques, cinq mémoires et cinq pages hors classe :

~~~powershell
$demoInput = "outputs/demo-j4/input"
$demoOutput = "outputs/demo-j4/output"
New-Item -ItemType Directory -Force -Path $demoInput | Out-Null
$memoryPages = @(Get-ChildItem "data/synthetic/images" -Filter "SYN_M_*.jpg" | Sort-Object Name | Select-Object -First 5)
$otherPages = @(Get-ChildItem "data/synthetic/images" -Filter "SYN_A_*.jpg" | Sort-Object Name | Select-Object -First 5)
$demoPages = @($memoryPages) + @($otherPages)
if ($demoPages.Count -ne 10) {
    throw "Le jeu de démonstration doit contenir cinq pages de chaque classe."
}
$demoPages | Copy-Item -Destination $demoInput
if ((Get-ChildItem $demoInput -Filter "*.jpg").Count -ne 10) {
    throw "Le dossier de démonstration doit contenir exactement 10 pages."
}
~~~

## Déroulé chronométré

- **0:00–1:00** — Besoin : repérer les mémoires, extraire quatre champs et créer un catalogue.
- **1:00–2:00** — Contrat des données et origine synthétique; rappeler que le test principal reste fermé.
- **2:00–3:00** — Montrer les dix fichiers d’entrée et les poids utilisés.
- **3:00–6:00** — Lancer l’inférence :

~~~powershell
python -m archivage run --input $demoInput --output $demoOutput --models models --source-type synthetic
~~~

- **6:00–7:30** — Ouvrir outputs/demo-j4/output/catalogue.csv; vérifier le nombre de lignes, les quatre champs et la confiance. Montrer errors.json s’il existe.
- **7:30–8:30** — Expliquer localization_mode et le repli documenté par régression; signaler explicitement tout mode heuristique.
- **8:30–9:30** — Présenter séparément le workflow hébergé #5 : 377/400 champs exacts, 79/100 pages avec quatre champs exacts, mAP@0,5 = 0,913. Ces mesures concernent le lot indépendant de couvertures positives, pas cette démonstration ni le test scellé.
- **9:30–10:00** — Limites et suite : pages synthétiques, faux positifs non mesurés sur le lot positif, ouverture du test principal seulement à la date prévue.

## Vérifications à consigner pendant la démonstration

- Date, commit Git et commande réellement exécutée.
- Nombre de pages d’entrée et de lignes produites dans le CSV.
- Présence des colonnes attendues et modes réellement employés.
- Toute erreur, absence de poids ou bascule en mode dégradé.

Ne pas cocher la démonstration comme exécutée avant d’avoir observé le CSV produit. Ne jamais ouvrir data/synthetic/sealed/test_set.aes.zip avant le 18 décembre 2026.
