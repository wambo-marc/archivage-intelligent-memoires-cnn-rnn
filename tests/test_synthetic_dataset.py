from __future__ import annotations

import json
import secrets
from collections import Counter
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw

from archivage.contracts import validate_annotations, validate_documents
from archivage.secure_archive import read_encrypted_zip
from archivage.synthetic import _font, _wrap_lines, generate_field_evaluation

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "synthetic"


def test_public_synthetic_dataset_is_complete_and_redacted() -> None:
    documents = json.loads((DATA / "documents.json").read_text(encoding="utf-8"))
    annotations = json.loads((DATA / "annotations.json").read_text(encoding="utf-8"))
    stats = json.loads((DATA / "dataset_stats.json").read_text(encoding="utf-8"))

    validate_documents(documents)
    validate_annotations(annotations)
    assert len(documents) == stats["public_train_validation_pages"] == 170
    assert len(annotations) == len(documents)
    assert {row["split"] for row in documents} == {"train", "validation"}
    assert Counter(row["split"] for row in documents) == {
        "train": 140,
        "validation": 30,
    }
    assert Counter(row["type_reel"] for row in documents) == {
        "memoire": 128,
        "autre": 42,
    }
    assert all(row["source_type"] == "synthetic" for row in documents)
    assert stats["source_type"] == "synthetic"
    assert stats["total_pages"] == 200
    assert stats["annotated_memory_covers"] == 150
    assert stats["sealed_test_pages"] == 30
    assert stats["test_by_class"] == {"memoire": 22, "autre": 8}
    assert sum(stats["test_by_memory_year"].values()) == 22
    assert "no human agreement claimed" in stats["interannotator_agreement"]

    annotations_by_id = {row["doc_id"]: row for row in annotations}
    for document in documents:
        image_path = DATA / document["path"]
        assert image_path.is_file()
        with Image.open(image_path) as image:
            assert image.size == (1000, 1414)
        if document["type_reel"] == "memoire":
            assert len(annotations_by_id[document["doc_id"]]["boxes"]) == 4


def test_field_evaluation_is_separate_and_has_one_hundred_pages() -> None:
    stats_path = ROOT / "data" / "field_eval" / "dataset_stats.json"
    stats = json.loads(stats_path.read_text(encoding="utf-8"))
    assert stats["source_type"] == "synthetic"
    assert stats["pages"] == stats["memory_covers"] == 100
    assert stats["titles_unique"] is True
    assert stats["author_names_unique"] is True
    assert stats["supervisor_names_unique"] is True
    assert stats["vocabulary_pool_distinct_from_training"] is True
    assert stats["training_or_validation_use"] == 0


def test_field_evaluation_generator_seals_unique_records(tmp_path: Path) -> None:
    root = tmp_path / "field_eval"
    password = secrets.token_urlsafe(24)
    generate_field_evaluation(
        root,
        seed=20261210,
        password=password,
        public_hash_path=tmp_path / "field_eval.sha256",
    )

    with read_encrypted_zip(root / "sealed" / "field_eval_100.aes.zip", password) as archive:
        assert len(archive.namelist()) == 102
        documents = json.loads(archive.read("documents.test.json"))
        annotations = json.loads(archive.read("annotations.test.json"))
        annotations_by_id = {row["doc_id"]: row for row in annotations}
        assert len(documents) == len(annotations) == 100
        assert len({row["fields"]["titre"] for row in annotations}) == 100
        assert len({row["fields"]["auteurs"][0] for row in annotations}) == 100
        assert len({row["fields"]["encadrants"][0] for row in annotations}) == 100
        for document in documents:
            assert document["split"] == "test"
            assert document["source_type"] == "synthetic"
            with Image.open(BytesIO(archive.read(document["path"]))) as image:
                assert image.size == (1000, 1414)
            assert annotations_by_id[document["doc_id"]]["fields"]["titre"]
    assert not (root / "images").exists()


def test_long_synthetic_title_wraps_inside_the_localization_zone() -> None:
    image = Image.new("RGB", (1000, 1414), "white")
    draw = ImageDraw.Draw(image)
    font = _font(32)
    title = "Extraction de données sur les pages universitaires — étude 001"
    lines = _wrap_lines(draw, title, font, 720).splitlines()

    assert len(lines) > 1
    assert " ".join(lines) == title
    assert all(draw.textlength(line, font=font) <= 720 for line in lines)
