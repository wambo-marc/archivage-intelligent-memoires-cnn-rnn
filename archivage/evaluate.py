"""Evaluate predictions against an opened sealed test archive."""

from __future__ import annotations

import argparse
import csv
import json
import shutil
import tempfile
import unicodedata
from getpass import getpass
from pathlib import Path
from typing import Any

from .contracts import (
    read_json_array,
    validate_annotations,
    validate_documents,
    validate_extractions,
    validate_predictions,
    write_json,
)
from .pipeline import process_folder
from .secure_archive import read_encrypted_zip, safe_extract_zip


def box_iou(first: list[float], second: list[float]) -> float:
    x1 = max(first[0], second[0])
    y1 = max(first[1], second[1])
    x2 = min(first[2], second[2])
    y2 = min(first[3], second[3])
    intersection = max(0.0, x2 - x1) * max(0.0, y2 - y1)
    area_a = max(0.0, first[2] - first[0]) * max(0.0, first[3] - first[1])
    area_b = max(0.0, second[2] - second[0]) * max(0.0, second[3] - second[1])
    union = area_a + area_b - intersection
    return intersection / union if union else 0.0


def _average_precision(scores: list[tuple[float, int]], positives: int) -> float:
    if positives == 0:
        return 0.0
    scores.sort(key=lambda item: item[0], reverse=True)
    true_positives = 0
    false_positives = 0
    points: list[tuple[float, float]] = []
    for _, correct in scores:
        true_positives += correct
        false_positives += 1 - correct
        recall = true_positives / positives
        precision = true_positives / max(true_positives + false_positives, 1)
        points.append((recall, precision))
    total = 0.0
    for threshold in (step / 100 for step in range(101)):
        total += max((p for r, p in points if r >= threshold), default=0.0)
    return total / 101


def evaluate(
    documents: list[dict[str, Any]],
    annotations: list[dict[str, Any]],
    predictions: list[dict[str, Any]],
    extractions: list[dict[str, Any]],
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    truth = {row["doc_id"]: row for row in documents}
    annotations_by_id = {row["doc_id"]: row for row in annotations}
    predictions_by_id = {row["doc_id"]: row for row in predictions}
    extraction_by_id = {row["doc_id"]: row for row in extractions}

    tp = fp = fn = 0
    field_correct = field_total = 0
    field_pages_exact = field_pages_evaluated = 0
    error_rows: list[dict[str, Any]] = []
    for doc_id, doc in truth.items():
        actual = doc["type_reel"]
        predicted = (
            "memoire"
            if predictions_by_id.get(doc_id, {}).get("score_memoire", 0.0) >= 0.5
            else "autre"
        )
        if actual == "memoire" and predicted == "memoire":
            tp += 1
        elif actual == "autre" and predicted == "memoire":
            fp += 1
        elif actual == "memoire" and predicted == "autre":
            fn += 1
        if actual != predicted:
            error_rows.append({
                "doc_id": doc_id,
                "field": "classification",
                "expected_present": actual == "memoire",
                "predicted_present": predicted == "memoire",
                "reason": "class_mismatch",
            })

        if actual != "memoire":
            continue
        truth_fields = annotations_by_id.get(doc_id, {}).get("fields", {})
        found = extraction_by_id.get(doc_id, {})
        page_correct = True
        page_fields = 0
        for field in ("titre", "auteurs", "encadrants", "annee"):
            if field not in truth_fields:
                continue
            page_fields += 1
            field_total += 1
            field_matches = _normalize(found.get(field)) == _normalize(truth_fields[field])
            if field_matches:
                field_correct += 1
            else:
                page_correct = False
                error_rows.append(
                    {
                        "doc_id": doc_id,
                        "field": field,
                        "expected_present": bool(truth_fields[field]),
                        "predicted_present": bool(found.get(field)),
                        "reason": "exact_match_failed",
                    }
                )
        if page_fields == 4:
            field_pages_evaluated += 1
            field_pages_exact += int(page_correct)

    box_scores: dict[str, list[tuple[float, int]]] = {label: [] for label in ("titre", "auteurs", "encadrants", "annee")}
    box_positives = {label: 0 for label in box_scores}
    for doc_id, annotation in annotations_by_id.items():
        gt_by_label = {row["label"]: row["bbox"] for row in annotation.get("boxes", [])}
        pred_boxes = predictions_by_id.get(doc_id, {}).get("boxes", [])
        for label in box_scores:
            if label in gt_by_label:
                box_positives[label] += 1
            label_predictions = sorted(
                (row for row in pred_boxes if row.get("label") == label),
                key=lambda row: float(row.get("score", 0.0)),
                reverse=True,
            )
            matched_gt = False
            for pred in label_predictions:
                overlaps = label in gt_by_label and box_iou(gt_by_label[label], pred["bbox"]) >= 0.5
                correct = int(overlaps and not matched_gt)
                if correct:
                    matched_gt = True
                box_scores[label].append((float(pred.get("score", 0.0)), correct))
                if label in gt_by_label and not correct:
                    error_rows.append({
                        "doc_id": doc_id,
                        "field": f"box:{label}",
                        "expected_present": True,
                        "predicted_present": True,
                        "reason": "duplicate_or_iou_below_0_5",
                    })
            if label in gt_by_label and not matched_gt and not label_predictions:
                error_rows.append({
                    "doc_id": doc_id,
                    "field": f"box:{label}",
                    "expected_present": True,
                    "predicted_present": False,
                    "reason": "box_missing",
                })

    per_class_ap = {
        label: _average_precision(box_scores[label], box_positives[label])
        for label in box_scores
        if box_positives[label]
    }
    recall = tp / (tp + fn) if tp + fn else 0.0
    metrics = {
        "documents": len(truth),
        "classification": {
            "memory_recall": recall,
            "memory_precision": tp / (tp + fp) if tp + fp else 0.0,
            "true_positive": tp,
            "false_positive": fp,
            "false_negative": fn,
        },
        "field_exact_rate": field_correct / field_total if field_total else 0.0,
        "field_exact_count": field_correct,
        "field_count": field_total,
        "field_page_exact_rate": field_pages_exact / field_pages_evaluated if field_pages_evaluated else 0.0,
        "field_pages_exact": field_pages_exact,
        "field_pages_evaluated": field_pages_evaluated,
        "field_documents": sum(row.get("type_reel") == "memoire" for row in documents),
        "box_ap50_by_class": per_class_ap,
        "map50": sum(per_class_ap.values()) / len(per_class_ap) if per_class_ap else 0.0,
        "localization_modes": {
            mode: sum(row.get("localization_mode") == mode for row in predictions)
            for mode in ("yolo", "regression", "fixed", "not_applicable")
        },
        "errors_audited": min(30, len(error_rows)),
    }
    return metrics, error_rows[:30]


def _normalize(value: Any) -> Any:
    if isinstance(value, str):
        return " ".join(unicodedata.normalize("NFKC", value).casefold().split())
    if isinstance(value, list):
        return [_normalize(item) for item in value]
    return value


def evaluate_archive(
    archive_path: str | Path,
    output_dir: str | Path,
    *,
    model_dir: str | Path = "models",
    password: str | None = None,
) -> dict[str, Any]:
    password = password or getpass("Mot de passe du test scellé : ")
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="archivage-test-") as temporary:
        root = Path(temporary)
        with read_encrypted_zip(archive_path, password) as archive:
            safe_extract_zip(archive, root)
        documents = read_json_array(root / "documents.test.json")
        annotations = read_json_array(root / "annotations.test.json")
        validate_documents(documents)
        validate_annotations(annotations)
        if not documents:
            raise ValueError("The sealed test archive has no documents")
        run_dir = root / "run"
        counts = process_folder(
            root / "images",
            run_dir,
            model_dir=model_dir,
            source_type=documents[0].get("source_type", "synthetic"),
        )
        shutil.copy2(run_dir / "catalogue.csv", output / "catalogue.csv")
        predictions = read_json_array(run_dir / "predictions.json")
        extractions = read_json_array(run_dir / "extraction.json")
        validate_predictions(predictions)
        validate_extractions(extractions)
        metrics, errors = evaluate(documents, annotations, predictions, extractions)
        metrics["pipeline_counts"] = counts
        write_json(output / "metrics.json", metrics)
        with (output / "audit_30_erreurs.csv").open(
            "w", newline="", encoding="utf-8-sig"
        ) as stream:
            writer = csv.DictWriter(
                stream,
                fieldnames=["doc_id", "field", "expected_present", "predicted_present", "reason"],
            )
            writer.writeheader()
            writer.writerows(errors)
    return metrics


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", default="data/synthetic/sealed/test_set.aes.zip")
    parser.add_argument("--output", default="outputs/evaluation")
    parser.add_argument("--models", default="models")
    args = parser.parse_args()
    result = evaluate_archive(args.archive, args.output, model_dir=args.models)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
