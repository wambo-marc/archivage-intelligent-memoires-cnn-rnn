"""Lecture et validation des contrats d'échange JSON."""

from __future__ import annotations

import json
import re
from pathlib import Path, PurePosixPath
from typing import Any

LABELS = {"titre", "auteurs", "encadrants", "annee"}
SPLITS = {"train", "validation", "test"}
TYPES = {"memoire", "autre"}
SOURCE_TYPES = {"archive_autorisee", "public", "synthetic"}
PREDICTION_MODES = {"fused", "image_only", "text_only", "heuristic"}
LOCALIZATION_MODES = {"yolo", "regression", "fixed", "not_applicable"}


class ContractError(ValueError):
    """Raised when an exchanged JSON file violates the frozen contract."""


def read_json_array(path: str | Path) -> list[dict[str, Any]]:
    source = Path(path)
    try:
        payload = json.loads(source.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ContractError(f"Cannot read JSON file {source}: {exc}") from exc
    if not isinstance(payload, list) or any(not isinstance(row, dict) for row in payload):
        raise ContractError(f"{source} must contain a JSON array of objects")
    return payload


def write_json(path: str | Path, payload: Any) -> None:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def validate_documents(rows: list[dict[str, Any]]) -> None:
    seen: set[str] = set()
    for index, row in enumerate(rows):
        prefix = f"documents[{index}]"
        required = {"doc_id", "path", "split", "type_reel", "source_type"}
        missing = required - row.keys()
        if missing:
            raise ContractError(f"{prefix} is missing {sorted(missing)}")
        doc_id = row["doc_id"]
        if not isinstance(doc_id, str) or not doc_id.strip():
            raise ContractError(f"{prefix}.doc_id must be a non-empty string")
        if doc_id in seen:
            raise ContractError(f"duplicate doc_id: {doc_id}")
        seen.add(doc_id)
        if not isinstance(row["split"], str) or row["split"] not in SPLITS:
            raise ContractError(f"{prefix}.split must be one of {sorted(SPLITS)}")
        if not isinstance(row["type_reel"], str) or row["type_reel"] not in TYPES:
            raise ContractError(f"{prefix}.type_reel must be one of {sorted(TYPES)}")
        if not isinstance(row["source_type"], str) or row["source_type"] not in SOURCE_TYPES:
            raise ContractError(f"{prefix}.source_type must be one of {sorted(SOURCE_TYPES)}")
        if not isinstance(row["path"], str) or not row["path"].strip():
            raise ContractError(f"{prefix}.path must be a non-empty relative path")
        normalized_path = row["path"].replace("\\", "/")
        if (
            normalized_path.startswith("/")
            or re.match(r"^[A-Za-z]:", normalized_path)
            or ".." in PurePosixPath(normalized_path).parts
        ):
            raise ContractError(f"{prefix}.path must stay inside the dataset root")


def validate_box(box: list[float], *, context: str = "bbox") -> None:
    if not isinstance(box, (list, tuple)) or len(box) != 4:
        raise ContractError(f"{context} must contain four normalized coordinates")
    x1, y1, x2, y2 = box
    if not all(
        isinstance(value, (int, float)) and not isinstance(value, bool)
        for value in box
    ):
        raise ContractError(f"{context} coordinates must be numeric")
    if not (0 <= x1 < x2 <= 1 and 0 <= y1 < y2 <= 1):
        raise ContractError(f"{context} must satisfy 0 <= min < max <= 1")


def validate_annotations(rows: list[dict[str, Any]]) -> None:
    seen: set[str] = set()
    for index, row in enumerate(rows):
        prefix = f"annotations[{index}]"
        if not {"doc_id", "boxes", "transcription", "fields"} <= row.keys():
            raise ContractError(f"{prefix} requires doc_id, boxes, transcription and fields")
        if not isinstance(row["doc_id"], str) or not row["doc_id"].strip():
            raise ContractError(f"{prefix}.doc_id must be a non-empty string")
        if row["doc_id"] in seen:
            raise ContractError(f"duplicate annotation doc_id: {row['doc_id']}")
        seen.add(row["doc_id"])
        if not isinstance(row["boxes"], list):
            raise ContractError(f"{prefix}.boxes must be a list")
        labels: set[str] = set()
        for box_index, item in enumerate(row["boxes"]):
            if not isinstance(item, dict):
                raise ContractError(f"{prefix}.boxes[{box_index}] must be an object")
            label = item.get("label")
            if not isinstance(label, str) or label not in LABELS:
                raise ContractError(f"{prefix}.boxes[{box_index}] has an unknown label")
            if label in labels:
                raise ContractError(f"{prefix} repeats label {item['label']}")
            labels.add(label)
            validate_box(item.get("bbox", []), context=f"{prefix}.boxes[{box_index}].bbox")
        if not isinstance(row["transcription"], str):
            raise ContractError(f"{prefix}.transcription must be a string")
        fields = row["fields"]
        required_fields = {"titre", "auteurs", "encadrants", "annee"}
        if not isinstance(fields, dict) or not required_fields <= fields.keys():
            raise ContractError(f"{prefix}.fields requires {sorted(required_fields)}")
        if not isinstance(fields["titre"], str):
            raise ContractError(f"{prefix}.fields.titre must be a string")
        if not isinstance(fields["auteurs"], list) or not all(isinstance(v, str) for v in fields["auteurs"]):
            raise ContractError(f"{prefix}.fields.auteurs must be a list of strings")
        if not isinstance(fields["encadrants"], list) or not all(isinstance(v, str) for v in fields["encadrants"]):
            raise ContractError(f"{prefix}.fields.encadrants must be a list of strings")
        if fields["annee"] is not None and (
            not isinstance(fields["annee"], int)
            or isinstance(fields["annee"], bool)
            or not 1900 <= fields["annee"] <= 2100
        ):
            raise ContractError(f"{prefix}.fields.annee must be an integer from 1900 to 2100 or null")


def _validate_probability(value: Any, *, context: str) -> None:
    if (
        not isinstance(value, (int, float))
        or isinstance(value, bool)
        or not 0 <= value <= 1
    ):
        raise ContractError(f"{context} must be a number between 0 and 1")


def validate_predictions(rows: list[dict[str, Any]]) -> None:
    seen: set[str] = set()
    required = {
        "doc_id",
        "score_cnn",
        "score_texte",
        "score_memoire",
        "boxes",
        "mode",
        "localization_mode",
    }
    for index, row in enumerate(rows):
        prefix = f"predictions[{index}]"
        if set(row) != required:
            raise ContractError(f"{prefix} must contain exactly {sorted(required)}")
        doc_id = row["doc_id"]
        if not isinstance(doc_id, str) or not doc_id.strip():
            raise ContractError(f"{prefix}.doc_id must be a non-empty string")
        if doc_id in seen:
            raise ContractError(f"duplicate prediction doc_id: {doc_id}")
        seen.add(doc_id)
        _validate_probability(row["score_cnn"], context=f"{prefix}.score_cnn")
        _validate_probability(row["score_memoire"], context=f"{prefix}.score_memoire")
        if row["score_texte"] is not None:
            _validate_probability(row["score_texte"], context=f"{prefix}.score_texte")
        if not isinstance(row["mode"], str) or row["mode"] not in PREDICTION_MODES:
            raise ContractError(f"{prefix}.mode is unknown")
        if (
            not isinstance(row["localization_mode"], str)
            or row["localization_mode"] not in LOCALIZATION_MODES
        ):
            raise ContractError(f"{prefix}.localization_mode is unknown")
        if not isinstance(row["boxes"], list):
            raise ContractError(f"{prefix}.boxes must be a list")
        labels: set[str] = set()
        for box_index, item in enumerate(row["boxes"]):
            box_context = f"{prefix}.boxes[{box_index}]"
            if not isinstance(item, dict) or set(item) != {"label", "bbox", "score"}:
                raise ContractError(f"{box_context} must contain label, bbox and score")
            label = item["label"]
            if not isinstance(label, str) or label not in LABELS:
                raise ContractError(f"{box_context}.label is unknown")
            if label in labels:
                raise ContractError(f"{prefix} repeats predicted label {label}")
            labels.add(label)
            validate_box(item["bbox"], context=f"{box_context}.bbox")
            _validate_probability(item["score"], context=f"{box_context}.score")


def validate_extractions(rows: list[dict[str, Any]]) -> None:
    seen: set[str] = set()
    required = {"doc_id", "titre", "auteurs", "encadrants", "annee", "confiance"}
    for index, row in enumerate(rows):
        prefix = f"extraction[{index}]"
        if set(row) != required:
            raise ContractError(f"{prefix} must contain exactly {sorted(required)}")
        doc_id = row["doc_id"]
        if not isinstance(doc_id, str) or not doc_id.strip():
            raise ContractError(f"{prefix}.doc_id must be a non-empty string")
        if doc_id in seen:
            raise ContractError(f"duplicate extraction doc_id: {doc_id}")
        seen.add(doc_id)
        if not isinstance(row["titre"], str):
            raise ContractError(f"{prefix}.titre must be a string")
        for field in ("auteurs", "encadrants"):
            if not isinstance(row[field], list) or not all(
                isinstance(value, str) for value in row[field]
            ):
                raise ContractError(f"{prefix}.{field} must be a list of strings")
        year = row["annee"]
        if year is not None and (
            not isinstance(year, int) or isinstance(year, bool) or not 1900 <= year <= 2100
        ):
            raise ContractError(f"{prefix}.annee must be an integer from 1900 to 2100 or null")
        _validate_probability(row["confiance"], context=f"{prefix}.confiance")


def validate_split_isolation(rows: list[dict[str, Any]]) -> None:
    """Reject a doc_id listed more than once, including across different splits."""
    validate_documents(rows)
