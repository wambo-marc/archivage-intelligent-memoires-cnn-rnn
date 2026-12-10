from __future__ import annotations

import sys
from types import SimpleNamespace

from PIL import Image

from archivage.cli import build_parser
from archivage.ocr import image_to_text


def test_ocr_wrapper_passes_language_and_page_mode(monkeypatch) -> None:
    observed = {}

    def fake_ocr(image, *, lang, config):
        observed.update({"size": image.size, "lang": lang, "config": config})
        return "texte synthétique"

    monkeypatch.setitem(
        sys.modules,
        "pytesseract",
        SimpleNamespace(image_to_string=fake_ocr),
    )
    result = image_to_text(Image.new("RGB", (20, 30), "white"))
    assert result == "texte synthétique"
    assert observed == {"size": (20, 30), "lang": "fra+eng", "config": "--psm 6"}


def test_cli_exposes_all_delivery_commands() -> None:
    parser = build_parser()
    for command in (
        "generate-synthetic",
        "generate-field-eval",
        "train",
        "seal-test",
        "run",
        "evaluate",
    ):
        assert command in parser._subparsers._group_actions[0].choices
