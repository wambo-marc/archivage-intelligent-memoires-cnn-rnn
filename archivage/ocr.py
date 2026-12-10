"""Tesseract OCR wrapper. The Tesseract executable and French language pack are installed separately."""

from __future__ import annotations

from PIL import Image


def image_to_text(image: Image.Image, *, lang: str = "fra+eng", psm: int = 6) -> str:
    try:
        import pytesseract
    except ImportError as exc:
        raise RuntimeError("Install the pinned Python requirements first") from exc
    try:
        return pytesseract.image_to_string(
            image.convert("RGB"),
            lang=lang,
            config=f"--psm {psm}",
        )
    except pytesseract.TesseractNotFoundError as exc:
        raise RuntimeError(
            "Tesseract is missing. Install the Tesseract binary and French language data."
        ) from exc
    except pytesseract.TesseractError as exc:
        raise RuntimeError(f"Tesseract could not process this image: {exc}") from exc
