# Checklist de publication

Projet du **Groupe 12 — Traitement d’images — participant unique**. Dépôt public : <https://github.com/wambo-marc/archivage-intelligent-memoires-cnn-rnn>.

## Réalisé — sprint v0.1, 10 décembre 2026

- [x] Dépôt public créé; le groupe, la spécialité et le participant unique sont indiqués.
- [x] Jeu principal de 200 pages synthétiques documenté : 140 train, 30 validation et 30 test scellé.
- [x] Jeu indépendant de 100 couvertures positives généré et évalué; aucun usage au train ou à la validation.
- [x] MobileNetV3, GRU et régresseur entraînés; poids, code, métriques, CSV et audit archivés.
- [x] Correctif OCR évalué par le workflow hébergé #5 (https://github.com/wambo-marc/archivage-intelligent-memoires-cnn-rnn/actions/runs/48535022986); Ruff et 25 tests pytest réussis.
- [x] Mesures corrigées publiées : 377/400 champs exacts (94,25 %), 79/100 pages avec quatre champs exacts, mAP@0,5 de 0,9132309.
- [x] Rapport PDF actualisé généré; deux pages (limite : cinq). Aperçus PNG conservés dans l’artefact du workflow.
- [x] Test principal toujours scellé; aucune de ses métriques n’est revendiquée.
- [x] Tag et release publique v0.1 conservés comme première baseline, avant le correctif OCR.

## À terminer pour v1.0

- [ ] Relire visuellement le PDF actualisé du workflow #5; la confirmation visuelle précédente portait sur la version initiale.
- [ ] Faire passer la CI documentaire de la PR #2, fusionner la mise à jour README/rapport/checklist et vérifier les liens sur main.
- [ ] Garder le test principal fermé jusqu’au 18 décembre 2026.
- [ ] À partir du 18 décembre, suivre les consignes du cours pour ouvrir et mesurer les 30 pages du test principal; ne pas mélanger ces résultats avec le lot indépendant de 100 couvertures.
- [ ] Vérifier les poids, le CSV, les métriques, le rapport et les tests sur le commit final.
- [ ] Créer et documenter le jalon v0.5 du 16 décembre, puis le tag final v1.0 au plus tard le 20 décembre 2026 à 23 h 59 (heure de Paris).
- [ ] Remettre le lien du dépôt et du tag final selon le canal du cours.
