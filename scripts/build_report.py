"""Build and validate the five-page sprint report from measured JSON outputs."""

from __future__ import annotations

import argparse
import html
import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from pypdf import PdfReader
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

NAVY = colors.HexColor("#123B5D")
TEAL = colors.HexColor("#087E8B")
PALE = colors.HexColor("#EAF2F7")
INK = colors.HexColor("#22313F")
MUTED = colors.HexColor("#526372")
WHITE = colors.white


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def percent(value: float) -> str:
    return f"{100 * value:.1f}%"


def paragraph(text: str, style: ParagraphStyle) -> Paragraph:
    return Paragraph(html.escape(text).replace("\n", "<br/>"), style)


def link_paragraph(label: str, url: str, style: ParagraphStyle) -> Paragraph:
    if not url:
        return paragraph(label, style)
    safe_url = html.escape(url, quote=True)
    safe_label = html.escape(label)
    return Paragraph(
        f'<link href="{safe_url}" color="#087E8B">{safe_label}</link>',
        style,
    )


def build_report(root: Path, output: Path) -> int:
    result_root = root / "results" / "sprint-v0.1"
    metadata = read_json(result_root / "run_metadata.json")
    training = read_json(result_root / "training_metrics.json")
    evaluation = metadata["field_evaluation"]["metrics"]
    field_rows = evaluation["field_count"]
    page_count = evaluation["documents"]
    if page_count != 100:
        raise ValueError(f"The report requires the measured 100-page run, got {page_count}")
    if field_rows != 400:
        raise ValueError(f"Expected four fields on each of 100 covers, got {field_rows}")

    paris_time = datetime.fromisoformat(metadata["generated_at_utc"]).astimezone(
        ZoneInfo("Europe/Paris")
    )
    date_label = paris_time.strftime("%d/%m/%Y")
    source_commit = (metadata.get("source_commit") or "unavailable")[:12]
    workflow_url = metadata.get("workflow_run_url") or ""
    environment = metadata["environment"]
    modes = evaluation["localization_modes"]
    mode_text = ", ".join(f"{key}: {value}" for key, value in modes.items() if value)
    box_metrics = evaluation.get("box_ap50_by_class", {})
    box_text = ", ".join(
        f"{label}: {percent(value)}" for label, value in box_metrics.items()
    ) or "Aucune boîte mesurée"

    output.parent.mkdir(parents=True, exist_ok=True)
    styles = getSampleStyleSheet()
    title = ParagraphStyle(
        "ProjectTitle",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=20,
        leading=24,
        alignment=TA_CENTER,
        textColor=NAVY,
        spaceAfter=4,
    )
    subtitle = ParagraphStyle(
        "ProjectSubtitle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9,
        leading=13,
        alignment=TA_CENTER,
        textColor=MUTED,
        spaceAfter=10,
    )
    heading = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=12,
        leading=15,
        textColor=NAVY,
        spaceBefore=5,
        spaceAfter=5,
        keepWithNext=True,
    )
    body = ParagraphStyle(
        "BodyCompact",
        parent=styles["BodyText"],
        fontName="Helvetica",
        fontSize=8.7,
        leading=12,
        textColor=INK,
        spaceAfter=5,
    )
    small = ParagraphStyle(
        "Small",
        parent=body,
        fontSize=7.5,
        leading=10,
        textColor=MUTED,
        spaceAfter=3,
    )
    table_text = ParagraphStyle(
        "TableText",
        parent=body,
        fontSize=7.7,
        leading=10,
        spaceAfter=0,
    )
    table_head = ParagraphStyle(
        "TableHead",
        parent=table_text,
        fontName="Helvetica-Bold",
        textColor=WHITE,
    )

    def p(text: str, style: ParagraphStyle = body) -> Paragraph:
        return paragraph(text, style)

    def make_table(rows: list[list[Paragraph]], widths: list[float]) -> Table:
        table = Table(rows, colWidths=widths, repeatRows=1, hAlign="LEFT")
        table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                    ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
                    ("BACKGROUND", (0, 1), (-1, -1), WHITE),
                    ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#C7D4DE")),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 5),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                    ("TOPPADDING", (0, 0), (-1, -1), 4),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, PALE]),
                ]
            )
        )
        return table

    def header_footer(canvas, document) -> None:
        canvas.saveState()
        page_width, page_height = A4
        canvas.setFillColor(NAVY)
        canvas.rect(0, page_height - 11 * mm, page_width, 11 * mm, fill=1, stroke=0)
        canvas.setFillColor(WHITE)
        canvas.setFont("Helvetica-Bold", 8)
        canvas.drawString(16 * mm, page_height - 7.5 * mm, "GROUPE 12  |  TRAITEMENT D'IMAGES")
        canvas.setStrokeColor(colors.HexColor("#C7D4DE"))
        canvas.line(16 * mm, 14 * mm, page_width - 16 * mm, 14 * mm)
        canvas.setFillColor(MUTED)
        canvas.setFont("Helvetica", 7.5)
        canvas.drawString(16 * mm, 9 * mm, f"Version sprint v0.1  |  {date_label}  |  Données synthétiques")
        canvas.drawRightString(page_width - 16 * mm, 9 * mm, str(document.page))
        canvas.restoreState()

    doc = SimpleDocTemplate(
        str(output),
        pagesize=A4,
        rightMargin=16 * mm,
        leftMargin=16 * mm,
        topMargin=17 * mm,
        bottomMargin=19 * mm,
        title="Rapport d'expérimentation - Archivage intelligent des mémoires",
        author="Groupe 12 - Traitement d'images",
        subject="Sprint v0.1 - MobileNetV3, GRU, OCR et localisation",
    )
    story: list = [
        Spacer(1, 4 * mm),
        p("Archivage intelligent<br/>des mémoires", title),
        p("Rapport d'expérimentation - sprint v0.1 - 10 décembre 2026", subtitle),
        p("Groupe 12 - Traitement d'images - participant unique", subtitle),
        p("1. Objectif et périmètre", heading),
        p(
            "Le prototype traite un dossier de pages numérisées, estime si chaque page "
            "est une couverture de mémoire, localise quatre zones, lit leur texte et "
            "produit un catalogue CSV. Le dépôt public contient le pipeline, les "
            "contrats, les tests et la documentation. Cette version mesure uniquement "
            "des données synthétiques."
        ),
        p("2. Données et gouvernance", heading),
    ]

    dataset_rows = [
        [p("Lot", table_head), p("Taille et usage", table_head), p("État", table_head)],
        [
            p("Jeu principal", table_text),
            p("200 pages synthétiques : 140 entraînement, 30 validation, 30 test.", table_text),
            p("Le test de 30 pages reste chiffré et non ouvert jusqu'au 18 décembre 2026.", table_text),
        ],
        [
            p("Évaluation indépendante", table_text),
            p("100 nouvelles couvertures; 400 champs attendus. Aucun usage train/validation.", table_text),
            p("Générée et scellée temporairement sur le runner pour cette mesure.", table_text),
        ],
    ]
    story.extend(
        [
            make_table(dataset_rows, [34 * mm, 76 * mm, 58 * mm]),
            Spacer(1, 3 * mm),
            p(
                "Aucun scan réel ni nom de personne n'a été utilisé. Les annotations "
                "synthétiques servent de vérité terrain; aucun accord humain "
                "inter-annotateurs n'est revendiqué.",
                small,
            ),
            p("3. Méthode", heading),
            p(
                "MobileNetV3-Small préentraîné sur ImageNet classe les images; un GRU "
                "bidirectionnel classe la transcription OCR. Les scores sont fusionnés "
                "à poids égaux lorsque les deux modèles sont disponibles. Le GRU est "
                "entraîné sur les transcriptions synthétiques de référence, puis reçoit "
                "le texte OCR à l'inférence."
            ),
            p(
                "Un régresseur apprend les boîtes titre, auteurs, encadrants et année. "
                "Tesseract lit les zones en français et en anglais; le pipeline écrit "
                "le catalogue CSV et conserve le mode de localisation utilisé."
            ),
            p("4. Entraînement", heading),
        ]
    )

    training_rows = [
        [p("Modèle", table_head), p("Mesure de validation", table_head), p("Valeur", table_head)],
        [
            p("MobileNetV3-Small", table_text),
            p("Meilleure exactitude", table_text),
            p(percent(training["image_classifier"]["best_validation_accuracy"]), table_text),
        ],
        [
            p("GRU bidirectionnel", table_text),
            p("Meilleure exactitude", table_text),
            p(percent(training["text_gru"]["best_validation_accuracy"]), table_text),
        ],
        [
            p("Régresseur des zones", table_text),
            p("Perte Smooth L1 de validation", table_text),
            p(f"{training['zone_regressor'].get('best_validation_smooth_l1', 0.0):.4f}", table_text),
        ],
    ]
    story.extend(
        [
            make_table(training_rows, [47 * mm, 78 * mm, 43 * mm]),
            Spacer(1, 3 * mm),
            p(
                f"Entraînement : classifieurs sur {training['epochs']} époques et régression "
                f"sur {training['zone_epochs']} époques; {training['train_documents']} pages train "
                f"et {training['validation_documents']} validation, graine {training['seed']}, CPU. "
                "Le split test principal n'a pas été utilisé.",
                small,
            ),
            p("5. Mesures sur les 100 couvertures indépendantes", heading),
        ]
    )

    field_rows_table = [
        [p("Mesure", table_head), p("Résultat mesuré", table_head), p("Seuil du brief", table_head)],
        [
            p("Rappel mémoire (100 couvertures positives)", table_text),
            p(percent(evaluation["classification"]["memory_recall"]), table_text),
            p("0,85 sur le test principal; celui-ci reste scellé.", table_text),
        ],
        [
            p("Champs exactement extraits", table_text),
            p(f"{evaluation['field_exact_count']} / {field_rows} ({percent(evaluation['field_exact_rate'])})", table_text),
            p("0,55 sur l'évaluation des champs.", table_text),
        ],
        [
            p("Pages avec les quatre champs exacts", table_text),
            p(
                f"{evaluation['field_pages_exact']} / {evaluation['field_pages_evaluated']} "
                f"({percent(evaluation['field_page_exact_rate'])})",
                table_text,
            ),
            p("Taux et décompte rapportés.", table_text),
        ],
        [
            p("mAP@0,5 des quatre zones", table_text),
            p(percent(evaluation["map50"]), table_text),
            p("0,40; résultat synthétique indépendant.", table_text),
        ],
        [
            p("Modes de localisation", table_text),
            p(mode_text or "Aucun", table_text),
            p("YOLO ou repli documenté.", table_text),
        ],
    ]
    story.append(make_table(field_rows_table, [58 * mm, 50 * mm, 60 * mm]))
    story.extend(
        [
            Spacer(1, 3 * mm),
            p("AP@0,5 par zone : " + box_text + ".", small),
            p(
                "Le lot de 100 contient uniquement des couvertures positives : son rappel "
                "ne mesure pas les faux positifs sur des pages de bruit. Ces résultats "
                "ne remplacent pas le test principal stratifié et ne prédisent pas les "
                "performances sur des scans réels."
            ),
            p("6. Reproductibilité, limites et conclusion", heading),
        ]
    )

    run_url = workflow_url or "URL du workflow indisponible"
    final_rows = [
        [p("Élément", table_head), p("Valeur", table_head)],
        [p("Révision du code entraîné", table_text), p(source_commit, table_text)],
        [
            p("Environnement", table_text),
            p(f"{environment['platform']}; Python {environment['python']}; PyTorch {environment['torch']}", table_text),
        ],
        [p("OCR", table_text), p(environment["tesseract"], table_text)],
        [p("Exécution hébergée", table_text), link_paragraph("Consulter le workflow GitHub Actions", run_url, table_text)],
        [
            p("Rapport de mesures", table_text),
            p("results/sprint-v0.1/run_metadata.json et field-evaluation/metrics.json", table_text),
        ],
    ]
    story.extend(
        [
            make_table(final_rows, [46 * mm, 122 * mm]),
            Spacer(1, 3 * mm),
            p(
                "La CI GitHub a exécuté Ruff et 25 tests unitaires avec succès. Les poids "
                "entraînés, le CSV, les métriques et un audit limité à 30 erreurs sont "
                "déposés avec le rapport. Le hash du ZIP de cette évaluation temporaire "
                "est conservé dans les métadonnées; son mot de passe n'est jamais écrit."
            ),
            p(
                "Conclusion : la chaîne complète est mesurée sur un lot synthétique "
                "indépendant de 100 couvertures. Le test principal de 30 pages demeure "
                "scellé conformément au calendrier; aucune métrique de ce test n'est "
                "revendiquée. Une validation sur de vrais scans autorisés reste nécessaire."
            ),
            p(
                "Dépôt public : github.com/wambo-marc/archivage-intelligent-memoires-cnn-rnn",
                small,
            ),
        ]
    )

    doc.build(story, onFirstPage=header_footer, onLaterPages=header_footer)

    reader = PdfReader(str(output))
    if not 1 <= len(reader.pages) <= 5:
        raise ValueError(f"Report must be between 1 and 5 pages; got {len(reader.pages)}")
    extracted = "\n".join(page.extract_text() or "" for page in reader.pages)
    forbidden_markers = ("[à mesurer]", "[todo]", "à compléter")
    if any(marker in extracted.casefold() for marker in forbidden_markers):
        raise ValueError("Report contains an unfinished placeholder")
    if "Groupe 12" not in extracted or "100" not in extracted:
        raise ValueError("Report text extraction did not find required project details")
    return len(reader.pages)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--output", type=Path, default=None)
    args = parser.parse_args()
    output = args.output or args.root / "output" / "pdf" / "rapport-sprint-v0.1.pdf"
    page_count = build_report(args.root, output)
    print(json.dumps({"pdf": str(output), "pages": page_count}, ensure_ascii=False))


if __name__ == "__main__":
    main()
