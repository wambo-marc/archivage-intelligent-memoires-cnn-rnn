"""Normalisation OCR et extraction de champs par zone."""

from __future__ import annotations

import re
import unicodedata
from collections.abc import Mapping

YEAR_RE = re.compile(r"\b(?:19|20)\d{2}\b")
AUTHOR_MARKER = re.compile(r"(?i)\b(?:présenté|presente|rédigé|redige)\s+par\b")
SUPERVISOR_MARKER = re.compile(
    r"(?i)\b(?:encadré|encadre|dirigé|dirige|supervisé|supervise)\s+par\b"
)


def normalize_text(text: str) -> str:
    text = unicodedata.normalize("NFKC", text or "")
    text = text.replace("-\n", "").replace("\u00ad", "")
    return "\n".join(" ".join(line.split()) for line in text.splitlines()).strip()


def _clean_lines(text: str) -> list[str]:
    return [
        line.strip(" \t:;,.|-")
        for line in normalize_text(text).splitlines()
        if line.strip(" \t:;,.|-")
    ]


def _values_after_marker(text: str, marker: re.Pattern[str]) -> list[str]:
    match = marker.search(text)
    if not match:
        return []
    tail = text[match.end() :]
    values = _clean_lines(tail)
    return [value for value in values if value][:4]


def extract_fields(zone_text: Mapping[str, str], *, page_text: str = "") -> dict[str, object]:
    title_lines = _clean_lines(zone_text.get("titre", ""))
    excluded = {"mémoire", "memoire", "projet", "présenté par", "presente par"}
    title = " ".join(
        line
        for line in title_lines
        if line.casefold() not in excluded and not YEAR_RE.search(line)
    )

    authors_text = zone_text.get("auteurs", "")
    authors = _values_after_marker(authors_text, AUTHOR_MARKER)
    if not authors:
        authors = _clean_lines(authors_text)[:4]

    supervisors_text = zone_text.get("encadrants", "")
    supervisors = _values_after_marker(supervisors_text, SUPERVISOR_MARKER)
    if not supervisors:
        supervisors = _clean_lines(supervisors_text)[:4]

    year_text = zone_text.get("annee", "")
    year_match = YEAR_RE.search(year_text)
    if year_match is None:
        year_match = YEAR_RE.search("\n".join((*zone_text.values(), page_text)))
    year = int(year_match.group()) if year_match else None

    found = sum(bool(value) for value in (title, authors, supervisors, year))
    return {
        "titre": title,
        "auteurs": authors,
        "encadrants": supervisors,
        "annee": year,
        "confiance": round(found / 4, 3),
    }
