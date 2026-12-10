from __future__ import annotations

import csv

from PIL import Image

from archivage import pipeline


def test_degraded_folder_pipeline_writes_catalogue(tmp_path, monkeypatch) -> None:
    source = tmp_path / "pages"
    output = tmp_path / "run"
    models = tmp_path / "models"
    source.mkdir()
    models.mkdir()
    Image.new("RGB", (320, 450), "white").save(source / "SYN_M_1.jpg")

    def fake_ocr(_image: Image.Image) -> str:
        return "Mémoire universitaire de démonstration\nPrésenté par Amina Fictive\n2024"

    monkeypatch.setattr(pipeline, "image_to_text", fake_ocr)
    counts = pipeline.process_folder(
        source,
        output,
        model_dir=models,
        source_type="synthetic",
        device_name="cpu",
    )

    assert counts == {"images": 1, "processed": 1, "errors": 0, "memoires": 1}
    with (output / "catalogue.csv").open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == 1
    assert rows[0]["doc_id"] == "SYN_M_1"
    assert rows[0]["type_predit"] == "memoire"
    assert rows[0]["source_type"] == "synthetic"


def test_fixed_zone_mode_is_explicit(tmp_path) -> None:
    models = pipeline.InferenceModels(tmp_path, pipeline.torch.device("cpu"))
    boxes, mode = pipeline._boxes_for_image(
        Image.new("RGB", (100, 100), "white"),
        models,
        pipeline.torch.device("cpu"),
    )
    assert mode == "fixed"
    assert {row["label"] for row in boxes} == {
        "titre",
        "auteurs",
        "encadrants",
        "annee",
    }
