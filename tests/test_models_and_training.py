from __future__ import annotations

import torch

from archivage.models import (
    MobileNetPageClassifier,
    TextGRUClassifier,
    ZoneRegressor,
    build_vocab,
    encode_text,
)
from archivage.train import BoxRows, ImageRows, TextRows


def test_model_architectures_and_text_encoding() -> None:
    vocab = build_vocab(["mémoire intelligent", "rapport mémoire"])
    ids, length = encode_text("mémoire inconnu", vocab, max_length=8)
    assert length == 2
    assert len(ids) == 8

    text_model = TextGRUClassifier(len(vocab), embedding_dim=8, hidden_size=8)
    scores = text_model(torch.tensor([ids, ids]), torch.tensor([length, length]))
    assert scores.shape == (2, 2)

    image_model = MobileNetPageClassifier(pretrained=False)
    assert image_model.backbone.classifier[-1].out_features == 2

    box_model = ZoneRegressor()
    assert box_model(torch.zeros((1, 3, 224, 224))).shape == (1, 4, 4)


def test_training_datasets_load_image_text_and_boxes(tmp_path) -> None:
    from PIL import Image

    image_path = tmp_path / "page.jpg"
    Image.new("RGB", (100, 140), "white").save(image_path)
    row = {"doc_id": "SYN_M_1", "path": "page.jpg", "type_reel": "memoire"}
    annotation = {
        "doc_id": "SYN_M_1",
        "transcription": "mémoire fictif",
        "boxes": [
            {"label": "titre", "bbox": [0.1, 0.1, 0.9, 0.3]},
            {"label": "auteurs", "bbox": [0.1, 0.35, 0.9, 0.5]},
            {"label": "encadrants", "bbox": [0.1, 0.55, 0.9, 0.7]},
            {"label": "annee", "bbox": [0.3, 0.8, 0.7, 0.95]},
        ],
    }
    vocab = build_vocab([annotation["transcription"]])
    image, label = ImageRows([row], tmp_path)[0]
    tokens, text_label, length = TextRows(
        [row], {"SYN_M_1": annotation["transcription"]}, vocab
    )[0]
    box_image, targets = BoxRows(
        [row], {"SYN_M_1": annotation}, tmp_path
    )[0]
    assert image.shape == box_image.shape == (3, 224, 224)
    assert label == text_label == 1
    assert tokens.shape == (256,)
    assert length > 0
    assert targets.shape == (4, 4)
