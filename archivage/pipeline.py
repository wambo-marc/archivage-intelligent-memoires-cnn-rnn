"""End-to-end folder pipeline with explicit degraded fallbacks."""

from __future__ import annotations

import csv
import json
import logging
import re
from pathlib import Path
from typing import Any

import torch
from PIL import Image
from torchvision import transforms

from .contracts import validate_extractions, validate_predictions, write_json
from .fields import extract_fields
from .models import (
    MobileNetPageClassifier,
    TextGRUClassifier,
    encode_text,
)
from .ocr import image_to_text

LOGGER = logging.getLogger("archivage")
LABELS = ("titre", "auteurs", "encadrants", "annee")
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".tif", ".tiff", ".bmp"}
IMAGENET_MEAN = (0.485, 0.456, 0.406)
IMAGENET_STD = (0.229, 0.224, 0.225)
IMAGE_TRANSFORM = transforms.Compose(
    [
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize(IMAGENET_MEAN, IMAGENET_STD),
    ]
)
DEFAULT_BOXES = {
    "titre": [0.12, 0.22, 0.88, 0.48],
    "auteurs": [0.18, 0.52, 0.82, 0.67],
    "encadrants": [0.15, 0.68, 0.85, 0.83],
    "annee": [0.35, 0.88, 0.65, 0.97],
}
MEMORY_TERMS = re.compile(
    r"(?i)\b(mémoire|memoire|soutenu|soutenue|encadré|encadre|master|université|universite)\b"
)


def _load_state(model: torch.nn.Module, checkpoint: Path, device: torch.device) -> bool:
    if not checkpoint.is_file():
        return False
    state = torch.load(checkpoint, map_location=device, weights_only=True)
    model.load_state_dict(state)
    model.to(device).eval()
    return True


class InferenceModels:
    def __init__(self, model_dir: Path, device: torch.device) -> None:
        self.device = device
        self.image = MobileNetPageClassifier(pretrained=False).to(device).eval()
        self.has_image = _load_state(self.image, model_dir / "image_classifier.pt", device)

        vocab_path = model_dir / "text_vocab.json"
        checkpoint = model_dir / "text_gru.pt"
        self.vocab: dict[str, int] = {}
        self.text: TextGRUClassifier | None = None
        self.has_text = vocab_path.is_file() and checkpoint.is_file()
        if self.has_text:
            self.vocab = json.loads(vocab_path.read_text(encoding="utf-8"))
            self.text = TextGRUClassifier(len(self.vocab)).to(device).eval()
            _load_state(self.text, checkpoint, device)

        self.zone_regressor = None
        self.has_zone_regressor = False
        zone_path = model_dir / "zone_regressor.pt"
        if zone_path.is_file():
            from .models import ZoneRegressor

            self.zone_regressor = ZoneRegressor().to(device).eval()
            self.has_zone_regressor = _load_state(self.zone_regressor, zone_path, device)

        self.yolo = None
        yolo_path = model_dir / "yolo.pt"
        if yolo_path.is_file():
            try:
                from ultralytics import YOLO

                self.yolo = YOLO(str(yolo_path))
            except Exception as exc:  # Keep the documented fallback available.
                LOGGER.warning("Cannot load YOLO weights; using the box fallback: %s", exc)


def _score_image(model: MobileNetPageClassifier, image: Image.Image, device: torch.device) -> float:
    tensor = IMAGE_TRANSFORM(image.convert("RGB")).unsqueeze(0).to(device)
    with torch.inference_mode():
        return float(torch.softmax(model(tensor), dim=1)[0, 1].item())


def _score_text(model: TextGRUClassifier, text: str, vocab: dict[str, int], device: torch.device) -> float:
    ids, length = encode_text(text, vocab)
    tokens = torch.tensor([ids], dtype=torch.long, device=device)
    lengths = torch.tensor([length], dtype=torch.long)
    with torch.inference_mode():
        return float(torch.softmax(model(tokens, lengths), dim=1)[0, 1].item())


def _heuristic_score(text: str) -> float:
    return 0.8 if MEMORY_TERMS.search(text or "") else 0.2


def fuse_scores(score_cnn: float, score_text: float | None) -> float:
    """Equal-weight late fusion, or the available model score in degraded mode."""
    return score_cnn if score_text is None else 0.5 * score_cnn + 0.5 * score_text


def _boxes_for_image(
    image: Image.Image,
    models: InferenceModels,
    device: torch.device,
) -> tuple[list[dict[str, Any]], str]:
    if models.yolo is not None:
        try:
            result = models.yolo.predict(image, verbose=False)[0]
            names = result.names
            aliases = {"title": "titre", "author": "auteurs", "authors": "auteurs", "supervisor": "encadrants", "supervisors": "encadrants", "year": "annee"}
            best_by_label: dict[str, dict[str, Any]] = {}
            for xyxy, cls_id, confidence in zip(
                result.boxes.xyxyn.cpu().tolist(),
                result.boxes.cls.cpu().tolist(),
                result.boxes.conf.cpu().tolist(),
            ):
                label = names[int(cls_id)].casefold()
                label = aliases.get(label, label)
                if label in LABELS:
                    x1, y1, x2, y2 = (
                        max(0.0, min(1.0, float(value))) for value in xyxy
                    )
                    if x1 >= x2 or y1 >= y2:
                        continue
                    candidate = {
                        "label": label,
                        "bbox": [x1, y1, x2, y2],
                        "score": float(confidence),
                    }
                    if label not in best_by_label or candidate["score"] > best_by_label[label]["score"]:
                        best_by_label[label] = candidate
            if best_by_label:
                return [best_by_label[label] for label in LABELS if label in best_by_label], "yolo"
        except Exception as exc:
            LOGGER.warning("YOLO inference failed; using the box fallback: %s", exc)

    if models.has_zone_regressor and models.zone_regressor is not None:
        tensor = IMAGE_TRANSFORM(image.convert("RGB")).unsqueeze(0).to(device)
        with torch.inference_mode():
            raw = models.zone_regressor(tensor)[0].cpu().tolist()
        boxes = []
        for label, coords in zip(LABELS, raw):
            x1, y1, x2, y2 = coords
            x1, x2 = sorted((max(0.0, min(x1, 1.0)), max(0.0, min(x2, 1.0))))
            y1, y2 = sorted((max(0.0, min(y1, 1.0)), max(0.0, min(y2, 1.0))))
            if x2 - x1 > 0.01 and y2 - y1 > 0.01:
                boxes.append({"label": label, "bbox": [x1, y1, x2, y2], "score": 0.5})
        if boxes:
            return boxes, "regression"

    LOGGER.info("Using fixed-zone degraded fallback")
    return (
        [
            {"label": label, "bbox": bbox, "score": 0.1}
            for label, bbox in DEFAULT_BOXES.items()
        ],
        "fixed",
    )


def _crop(image: Image.Image, bbox: list[float]) -> Image.Image:
    width, height = image.size
    x1, y1, x2, y2 = bbox
    return image.crop(
        (
            round(x1 * width),
            round(y1 * height),
            round(x2 * width),
            round(y2 * height),
        )
    )


def process_folder(
    input_dir: str | Path,
    output_dir: str | Path,
    *,
    model_dir: str | Path = "models",
    source_type: str = "synthetic",
    device_name: str | None = None,
) -> dict[str, int]:
    source = Path(input_dir)
    output = Path(output_dir)
    models_path = Path(model_dir)
    if source_type not in {"archive_autorisee", "public", "synthetic"}:
        raise ValueError("source_type must be archive_autorisee, public or synthetic")
    if not source.is_dir():
        raise FileNotFoundError(f"Input folder does not exist: {source}")

    output.mkdir(parents=True, exist_ok=True)
    device = torch.device(device_name or ("cuda" if torch.cuda.is_available() else "cpu"))
    models = InferenceModels(models_path, device)
    if not models.has_image and not models.has_text:
        LOGGER.warning("No trained classifier weights found; using OCR keyword fallback")
    if not models.has_zone_regressor and models.yolo is None:
        LOGGER.warning("No trained box model found; using fixed-zone degraded fallback")

    predictions: list[dict[str, Any]] = []
    extractions: list[dict[str, Any]] = []
    catalog_rows: list[dict[str, Any]] = []
    errors: list[dict[str, str]] = []
    images = sorted(
        path for path in source.rglob("*")
        if path.is_file() and path.suffix.casefold() in IMAGE_EXTENSIONS
    )
    if not images:
        raise ValueError(f"No image files found in {source}")

    seen_doc_ids: set[str] = set()
    for path in images:
        doc_id = path.stem
        if doc_id in seen_doc_ids:
            errors.append({"path": str(path), "error": f"duplicate doc_id: {doc_id}"})
            continue
        seen_doc_ids.add(doc_id)
        try:
            with Image.open(path) as opened:
                image = opened.convert("RGB")
        except Exception as exc:
            errors.append({"path": str(path), "error": f"image_open: {exc}"})
            continue

        try:
            page_text = image_to_text(image)
        except RuntimeError as exc:
            LOGGER.warning("OCR unavailable for %s: %s", doc_id, exc)
            page_text = ""
            errors.append({"path": str(path), "error": f"ocr: {exc}"})

        score_cnn = _score_image(models.image, image, device) if models.has_image else 0.5
        score_text = (
            _score_text(models.text, page_text, models.vocab, device)
            if models.has_text and models.text is not None
            else None
        )
        if models.has_image and score_text is not None:
            score_memory = fuse_scores(score_cnn, score_text)
            mode = "fused"
        elif models.has_image:
            score_memory = score_cnn
            mode = "image_only"
        elif score_text is not None:
            score_memory = score_text
            mode = "text_only"
        else:
            score_memory = _heuristic_score(page_text)
            mode = "heuristic"

        predicted_type = "memoire" if score_memory >= 0.5 else "autre"
        if predicted_type == "memoire":
            boxes, localization_mode = _boxes_for_image(image, models, device)
        else:
            boxes, localization_mode = [], "not_applicable"
        zone_text: dict[str, str] =
        for box in boxes:
            try:
                zone_text[box["label"]] = image_to_text(_crop(image, box["bbox"]))
            except RuntimeError as exc:
                errors.append({"path": str(path), "error": f"ocr_zone:{box['label']}: {exc}"})
                zone_text[box["label"]] = ""

        fields = extract_fields(zone_text) if predicted_type == "memoire" else {
            "titre": "",
            "auteurs": [],
            "encadrants": [],
            "annee": None,
            "confiance": 0.0,
        }
        predictions.append(
            {
                "doc_id": doc_id,
                "score_cnn": round(score_cnn, 6),
                "score_texte": None if score_text is None else round(score_text, 6),
                "score_memoire": round(score_memory, 6),
                "boxes": boxes,
                "mode": mode,
                "localization_mode": localization_mode,
            }
        )
        extraction = {"doc_id": doc_id, **fields}
        extractions.append(extraction)
        catalog_rows.append(
            {
                "doc_id": doc_id,
                "type_predit": predicted_type,
                "titre": fields["titre"],
                "auteurs": json.dumps(fields["auteurs"], ensure_ascii=False),
                "encadrants": json.dumps(fields["encadrants"], ensure_ascii=False),
                "annee": fields["annee"] if fields["annee"] is not None else "",
                "confiance": fields["confiance"],
                "source_type": source_type,
            }
        )

    validate_predictions(predictions)
    validate_extractions(extractions)
    write_json(output / "predictions.json", predictions)
    write_json(output / "extraction.json", extractions)
    write_json(output / "errors.json", errors)
    fields = [
        "doc_id",
        "type_predit",
        "titre",
        "auteurs",
        "encadrants",
        "annee",
        "confiance",
        "source_type",
    ]
    with (output / "catalogue.csv").open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(catalog_rows)

    return {
        "images": len(images),
        "processed": len(catalog_rows),
        "errors": len(errors),
        "memoires": sum(row["type_predit"] == "memoire" for row in catalog_rows),
    }
