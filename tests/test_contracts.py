from __future__ import annotations

import pytest

from archivage.contracts import (
    ContractError,
    validate_annotations,
    validate_box,
    validate_documents,
    validate_extractions,
    validate_predictions,
)


def valid_document() -> dict[str, str]:
    return {
        "doc_id": "SYN_M_0001",
        "path": "images/SYN_M_0001.jpg",
        "split": "train",
        "type_reel": "memoire",
        "source_type": "synthetic",
    }


def test_documents_accept_valid_row() -> None:
    validate_documents([valid_document()])


def test_documents_reject_duplicate_ids() -> None:
    row = valid_document()
    with pytest.raises(ContractError, match="duplicate doc_id"):
        validate_documents([row, row.copy()])


def test_documents_reject_path_traversal() -> None:
    row = valid_document()
    row["path"] = "../private/page.jpg"
    with pytest.raises(ContractError, match="stay inside the dataset root"):
        validate_documents([row])


def test_documents_reject_windows_path_traversal() -> None:
    row = valid_document()
    row["path"] = r"..\private\page.jpg"
    with pytest.raises(ContractError, match="stay inside the dataset root"):
        validate_documents([row])


def test_box_coordinates_must_be_ordered_and_normalized() -> None:
    with pytest.raises(ContractError, match="0 <= min < max <= 1"):
        validate_box([0.8, 0.2, 0.1, 0.7])
    with pytest.raises(ContractError, match="numeric"):
        validate_box([0, 0, True, 1])


def test_annotations_require_field_ground_truth() -> None:
    row = {
        "doc_id": "SYN_M_0001",
        "boxes": [
            {"label": "titre", "bbox": [0.1, 0.1, 0.9, 0.3]},
        ],
        "transcription": "Exemple",
        "fields": {
            "titre": "Exemple",
            "auteurs": [],
            "encadrants": [],
            "annee": None,
        },
    }
    validate_annotations([row])


def test_prediction_and_extraction_outputs_match_frozen_contracts() -> None:
    validate_predictions(
        [
            {
                "doc_id": "SYN_M_0001",
                "score_cnn": 0.8,
                "score_texte": None,
                "score_memoire": 0.8,
                "boxes": [
                    {
                        "label": "titre",
                        "bbox": [0.1, 0.1, 0.9, 0.3],
                        "score": 0.7,
                    }
                ],
                "mode": "image_only",
                "localization_mode": "regression",
            }
        ]
    )
    validate_extractions(
        [
            {
                "doc_id": "SYN_M_0001",
                "titre": "Titre fictif",
                "auteurs": ["Nom fictif"],
                "encadrants": [],
                "annee": 2024,
                "confiance": 0.75,
            }
        ]
    )

    bad = {
        "doc_id": "SYN_M_0001",
        "score_cnn": 0.8,
        "score_texte": None,
        "score_memoire": 0.8,
        "boxes": [],
        "mode": "heuristic",
        "localization_mode": "fixed",
        "unexpected": "not permitted",
    }
    with pytest.raises(ContractError, match="exactly"):
        validate_predictions([bad])
