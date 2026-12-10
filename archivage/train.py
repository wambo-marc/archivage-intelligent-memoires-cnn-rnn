"""Train the CNN, GRU and lightweight field-box regressor on train/validation only."""

from __future__ import annotations

import argparse
import json
import random
from pathlib import Path
from typing import Any

import torch
from PIL import Image
from torch import nn
from torch.utils.data import DataLoader, Dataset
from torchvision import transforms

from .contracts import read_json_array, validate_annotations, validate_documents, write_json
from .models import (
    LABELS,
    MobileNetPageClassifier,
    TextGRUClassifier,
    ZoneRegressor,
    build_vocab,
    encode_text,
)

TRANSFORM = transforms.Compose(
    [
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize((0.485, 0.456, 0.406), (0.229, 0.224, 0.225)),
    ]
)


class ImageRows(Dataset):
    def __init__(self, rows: list[dict[str, Any]], root: Path) -> None:
        self.rows = rows
        self.root = root

    def __len__(self) -> int:
        return len(self.rows)

    def __getitem__(self, index: int) -> tuple[torch.Tensor, int]:
        row = self.rows[index]
        image_path = self.root / row["path"]
        with Image.open(image_path) as image:
            tensor = TRANSFORM(image.convert("RGB"))
        return tensor, int(row["type_reel"] == "memoire")


class TextRows(Dataset):
    def __init__(
        self,
        rows: list[dict[str, Any]],
        texts: dict[str, str],
        vocab: dict[str, int],
    ) -> None:
        self.rows = rows
        self.texts = texts
        self.vocab = vocab

    def __len__(self) -> int:
        return len(self.rows)

    def __getitem__(self, index: int) -> tuple[torch.Tensor, int, int]:
        row = self.rows[index]
        ids, length = encode_text(self.texts[row["doc_id"]], self.vocab)
        return torch.tensor(ids, dtype=torch.long), int(row["type_reel"] == "memoire"), length


class BoxRows(Dataset):
    def __init__(
        self,
        rows: list[dict[str, Any]],
        annotations: dict[str, dict[str, Any]],
        root: Path,
    ) -> None:
        self.rows = rows
        self.annotations = annotations
        self.root = root

    def __len__(self) -> int:
        return len(self.rows)

    def __getitem__(self, index: int) -> tuple[torch.Tensor, torch.Tensor]:
        row = self.rows[index]
        with Image.open(self.root / row["path"]) as image:
            tensor = TRANSFORM(image.convert("RGB"))
        target = [[0.0, 0.0, 0.0, 0.0] for _ in LABELS]
        for box in self.annotations.get(row["doc_id"], {}).get("boxes", []):
            target[LABELS.index(box["label"])] = box["bbox"]
        return tensor, torch.tensor(target, dtype=torch.float32)


def _accuracy(model: nn.Module, loader: DataLoader, device: torch.device, *, text: bool) -> float:
    model.eval()
    correct = total = 0
    with torch.inference_mode():
        for batch in loader:
            if text:
                tokens, labels, lengths = batch
                logits = model(tokens.to(device), lengths)
            else:
                images, labels = batch
                logits = model(images.to(device))
            correct += int((logits.argmax(1).cpu() == labels).sum().item())
            total += int(labels.numel())
    return correct / total if total else 0.0


def _fit_classifier(
    model: nn.Module,
    train_loader: DataLoader,
    validation_loader: DataLoader,
    output_path: Path,
    device: torch.device,
    *,
    epochs: int,
    text: bool,
) -> dict[str, float]:
    model.to(device)
    optimizer = torch.optim.AdamW(model.parameters(), lr=1e-4)
    criterion = nn.CrossEntropyLoss()
    best_accuracy = -1.0
    best_loss = float("inf")
    for epoch in range(epochs):
        model.train()
        running_loss = 0.0
        seen = 0
        for batch in train_loader:
            if text:
                tokens, labels, lengths = batch
                inputs = tokens.to(device)
                logits = model(inputs, lengths)
            else:
                images, labels = batch
                inputs = images.to(device)
                logits = model(inputs)
            labels = labels.to(device)
            loss = criterion(logits, labels)
            optimizer.zero_grad(set_to_none=True)
            loss.backward()
            optimizer.step()
            running_loss += float(loss.item()) * int(labels.numel())
            seen += int(labels.numel())

        val_accuracy = _accuracy(model, validation_loader, device, text=text)
        mean_loss = running_loss / max(seen, 1)
        if val_accuracy > best_accuracy or (
            val_accuracy == best_accuracy and mean_loss < best_loss
        ):
            best_accuracy = val_accuracy
            best_loss = mean_loss
            output_path.parent.mkdir(parents=True, exist_ok=True)
            torch.save(model.state_dict(), output_path)
        print(
            json.dumps(
                {
                    "epoch": epoch + 1,
                    "train_loss": round(mean_loss, 6),
                    "validation_accuracy": round(val_accuracy, 6),
                }
            )
        )
    return {"best_validation_accuracy": best_accuracy, "best_train_loss": best_loss}


def train_all(
    dataset_root: str | Path,
    model_dir: str | Path,
    *,
    epochs: int = 5,
    batch_size: int = 16,
    pretrained: bool = True,
    seed: int = 20261209,
    device_name: str | None = None,
) -> dict[str, Any]:
    random.seed(seed)
    torch.manual_seed(seed)
    root = Path(dataset_root)
    model_dir = Path(model_dir)
    documents = read_json_array(root / "documents.json")
    validate_documents(documents)
    if any(row.get("split") == "test" for row in documents):
        raise ValueError("Training manifest contains test records; refuse to train on sealed data")
    train_rows = [row for row in documents if row["split"] == "train"]
    val_rows = [row for row in documents if row["split"] == "validation"]
    if not train_rows or not val_rows:
        raise ValueError("Both train and validation splits are required")

    annotation_rows = read_json_array(root / "annotations.json")
    validate_annotations(annotation_rows)
    annotations = {row["doc_id"]: row for row in annotation_rows}
    document_ids = {row["doc_id"] for row in train_rows + val_rows}
    missing_annotations = document_ids - annotations.keys()
    if missing_annotations:
        raise ValueError(
            f"Training documents lack annotations: {sorted(missing_annotations)[:10]}"
        )
    texts = {
        doc_id: annotations.get(doc_id, {}).get("transcription", "")
        for doc_id in {row["doc_id"] for row in train_rows + val_rows}
    }
    train_texts = [texts[row["doc_id"]] for row in train_rows if row["doc_id"] in annotations]
    vocab = build_vocab(train_texts)
    model_dir.mkdir(parents=True, exist_ok=True)
    write_json(model_dir / "text_vocab.json", vocab)

    device = torch.device(device_name or ("cuda" if torch.cuda.is_available() else "cpu"))
    image_train = DataLoader(
        ImageRows(train_rows, root),
        batch_size=batch_size,
        shuffle=True,
        num_workers=0,
    )
    image_val = DataLoader(
        ImageRows(val_rows, root),
        batch_size=batch_size,
        shuffle=False,
        num_workers=0,
    )
    image_metrics = _fit_classifier(
        MobileNetPageClassifier(pretrained=pretrained),
        image_train,
        image_val,
        model_dir / "image_classifier.pt",
        device,
        epochs=epochs,
        text=False,
    )

    text_train_rows = [row for row in train_rows if row["doc_id"] in annotations]
    text_val_rows = [row for row in val_rows if row["doc_id"] in annotations]
    if not text_train_rows or not text_val_rows:
        raise ValueError("Transcriptions are required for train and validation records")
    text_train = DataLoader(
        TextRows(text_train_rows, texts, vocab),
        batch_size=batch_size,
        shuffle=True,
        num_workers=0,
    )
    text_val = DataLoader(
        TextRows(text_val_rows, texts, vocab),
        batch_size=batch_size,
        shuffle=False,
        num_workers=0,
    )
    text_metrics = _fit_classifier(
        TextGRUClassifier(len(vocab)),
        text_train,
        text_val,
        model_dir / "text_gru.pt",
        device,
        epochs=epochs,
        text=True,
    )

    annotated = {
        row["doc_id"]: row
        for row in annotation_rows
        if row.get("boxes")
    }
    box_train_rows = [
        row for row in train_rows
        if row["doc_id"] in annotated
        and all(
            label in {box["label"] for box in annotated[row["doc_id"]]["boxes"]}
            for label in LABELS
        )
    ]
    box_val_rows = [
        row for row in val_rows
        if row["doc_id"] in annotated
        and all(
            label in {box["label"] for box in annotated[row["doc_id"]]["boxes"]}
            for label in LABELS
        )
    ]
    box_metrics: dict[str, float] = {"trained": 0.0}
    if box_train_rows and box_val_rows:
        zone_model = ZoneRegressor().to(device)
        optimizer = torch.optim.AdamW(zone_model.parameters(), lr=1e-4)
        criterion = nn.SmoothL1Loss()
        best_loss = float("inf")
        train_boxes = DataLoader(
            BoxRows(box_train_rows, annotated, root),
            batch_size=batch_size,
            shuffle=True,
            num_workers=0,
        )
        val_boxes = DataLoader(
            BoxRows(box_val_rows, annotated, root),
            batch_size=batch_size,
            shuffle=False,
            num_workers=0,
        )
        for epoch in range(epochs):
            zone_model.train()
            for images, targets in train_boxes:
                prediction = zone_model(images.to(device))
                loss = criterion(prediction, targets.to(device))
                optimizer.zero_grad(set_to_none=True)
                loss.backward()
                optimizer.step()
            zone_model.eval()
            total_loss = 0.0
            total = 0
            with torch.inference_mode():
                for images, targets in val_boxes:
                    prediction = zone_model(images.to(device))
                    batch_loss = criterion(prediction, targets.to(device))
                    total_loss += float(batch_loss.item()) * int(images.size(0))
                    total += int(images.size(0))
            mean_loss = total_loss / max(total, 1)
            if mean_loss < best_loss:
                best_loss = mean_loss
                torch.save(zone_model.state_dict(), model_dir / "zone_regressor.pt")
            print(json.dumps({"zone_epoch": epoch + 1, "validation_smooth_l1": round(mean_loss, 6)}))
        box_metrics = {"best_validation_smooth_l1": best_loss, "trained": 1.0}

    metrics = {
        "seed": seed,
        "device": str(device),
        "epochs": epochs,
        "train_documents": len(train_rows),
        "validation_documents": len(val_rows),
        "image_classifier": image_metrics,
        "text_gru": text_metrics,
        "zone_regressor": box_metrics,
    }
    write_json(model_dir / "training_metrics.json", metrics)
    return metrics


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", default="data/synthetic")
    parser.add_argument("--models", default="models")
    parser.add_argument("--epochs", type=int, default=5)
    parser.add_argument("--batch-size", type=int, default=16)
    parser.add_argument("--seed", type=int, default=20261209)
    parser.add_argument("--device", default=None)
    parser.add_argument("--no-pretrained", action="store_true")
    args = parser.parse_args()
    result = train_all(
        args.data,
        args.models,
        epochs=args.epochs,
        batch_size=args.batch_size,
        pretrained=not args.no_pretrained,
        seed=args.seed,
        device_name=args.device,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
