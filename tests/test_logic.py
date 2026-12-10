from __future__ import annotations

import pytest

from archivage.evaluate import box_iou, evaluate
from archivage.fields import extract_fields, normalize_text
from archivage.pipeline import fuse_scores
from archivage.synthetic import _assign_splits


def test_equal_weight_fusion_and_single_model_fallback() -> None:
    assert fuse_scores(0.8, 0.6) == pytest.approx(0.7)
    assert fuse_scores(0.8, None) == 0.8


def test_field_extraction_from_zones() -> None:
    result = extract_fields(
        {
            "titre": "Archivage intelligent",
            "auteurs": "Présenté par\nAmina Démo",
            "encadrants": "Encadré par\nDr. Exemple",
            "annee": "2024",
        }
    )
    assert result["titre"] == "Archivage intelligent"
    assert result["auteurs"] == ["Amina Démo"]
    assert result["encadrants"] == ["Dr. Exemple"]
    assert result["annee"] == 2024
    assert result["confiance"] == 1.0


def test_normalization_removes_line_break_hyphenation() -> None:
    assert normalize_text("archi-\nvage  intelligent") == "archivage intelligent"


def test_box_iou_and_sealed_metrics() -> None:
    assert box_iou([0, 0, 1, 1], [0, 0, 1, 1]) == 1.0
    docs = [
        {
            "doc_id": "SYN_M_1",
            "type_reel": "memoire",
            "source_type": "synthetic",
        }
    ]
    annotations = [
        {
            "doc_id": "SYN_M_1",
            "boxes": [{"label": "titre", "bbox": [0.1, 0.1, 0.9, 0.3]}],
            "fields": {
                "titre": "Titre",
                "auteurs": ["A"],
                "encadrants": ["B"],
                "annee": 2024,
            },
        }
    ]
    predictions = [
        {
            "doc_id": "SYN_M_1",
            "score_memoire": 0.9,
            "boxes": [{"label": "titre", "bbox": [0.1, 0.1, 0.9, 0.3], "score": 0.9}],
        }
    ]
    extractions = [
        {
            "doc_id": "SYN_M_1",
            "titre": "Titre",
            "auteurs": ["A"],
            "encadrants": ["B"],
            "annee": 2024,
        }
    ]
    metrics, errors = evaluate(docs, annotations, predictions, extractions)
    assert metrics["classification"]["memory_recall"] == 1.0
    assert metrics["field_exact_rate"] == 1.0
    assert metrics["field_page_exact_rate"] == 1.0
    assert metrics["field_pages_evaluated"] == 1
    assert metrics["map50"] == 1.0
    assert errors == []


def test_synthetic_split_is_15_percent_stratified_by_year() -> None:
    memory_ids = list(range(150))
    other_ids = list(range(150, 200))
    years = {doc_id: 2023 + (doc_id % 4) for doc_id in memory_ids}
    splits = _assign_splits(memory_ids, other_ids, 7, years)
    assert len(splits) == 200
    assert sum(value == "test" for value in splits.values()) == 30
    assert sum(value == "validation" for value in splits.values()) == 30
    assert sum(splits[doc_id] == "test" for doc_id in memory_ids) == 22
    assert sum(splits[doc_id] == "test" for doc_id in other_ids) == 8
    for year in set(years.values()):
        assert any(splits[doc_id] == "test" for doc_id in memory_ids if years[doc_id] == year)


def test_title_lines_are_joined_and_year_falls_back_to_page_ocr() -> None:
    result = extract_fields(
        {
            "titre": "Indexation automatique des archives\\npédagogiques — étude 001",
            "auteurs": "Présenté par\\nNora Bah",
            "encadrants": "Encadré par\\nDr. Salma Sow",
            "annee": "",
        },
        page_text="UNIVERSITÉ DOCUMENT SYNTHÉTIQUE\\n2026",
    )
    assert result["titre"] == "Indexation automatique des archives pédagogiques — étude 001"
    assert result["annee"] == 2026
