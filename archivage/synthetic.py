"""Generate an explicitly synthetic dataset and encrypt its sealed test split."""

from __future__ import annotations

import io
import json
import random
from getpass import getpass
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont, ImageOps

from .contracts import write_json
from .secure_archive import read_encrypted_zip, write_encrypted_zip

MEMORY_TITLES = [
    "Archivage intelligent des mémoires universitaires",
    "Reconnaissance automatique des pages de garde",
    "Analyse de documents académiques par apprentissage profond",
    "Extraction de métadonnées dans les archives numériques",
    "Classification de rapports et mémoires par vision artificielle",
]
FIELD_EVAL_TITLES = [
    "Détection des anomalies dans les fonds numériques",
    "Indexation automatique des archives pédagogiques",
    "Reconnaissance de formulaires par réseaux récurrents",
    "Conception d’un moteur de recherche documentaire",
    "Analyse des métadonnées de bibliothèques numériques",
    "Apprentissage visuel pour la gestion des documents",
    "Étude de la qualité des scans patrimoniaux",
    "Extraction de données sur les pages universitaires",
    "Classification multimodale de dossiers académiques",
    "Traitement des couvertures par modèles neuronaux",
]
FIELD_EVAL_FIRST_NAMES = ["Salma", "Yanis", "Inès", "Moussa", "Clara", "Farid", "Nora", "Adam", "Aya", "Sami"]
FIELD_EVAL_LAST_NAMES = ["Diallo", "Mendy", "Traoré", "Camara", "Sow", "Barry", "Diarra", "Koné", "Sarr", "Bah"]

NOISE_TITLES = [
    "Facture de fournitures de bureau",
    "Sommaire du rapport trimestriel",
    "Article sur les réseaux de neurones",
    "Reçu de paiement et bon de commande",
    "Programme des conférences scientifiques",
]
FIRST_NAMES = ["Amina", "Noah", "Lina", "Elias", "Maya", "Ibrahim"]
LAST_NAMES = ["Kouam", "Ndi", "Fopa", "Meka", "Talla", "Biloa"]
TEMPLATES = (
    {"title_y": 0.28, "authors_y": 0.56, "supervisors_y": 0.73, "year_y": 0.92},
    {"title_y": 0.32, "authors_y": 0.60, "supervisors_y": 0.77, "year_y": 0.94},
    {"title_y": 0.25, "authors_y": 0.53, "supervisors_y": 0.71, "year_y": 0.90},
    {"title_y": 0.35, "authors_y": 0.61, "supervisors_y": 0.78, "year_y": 0.95},
    {"title_y": 0.29, "authors_y": 0.58, "supervisors_y": 0.75, "year_y": 0.91},
)


def _font(size: int, style: str = "sans") -> ImageFont.ImageFont:
    candidates = {
        "sans": ("C:/Windows/Fonts/arial.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
        "serif": ("C:/Windows/Fonts/times.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"),
        "humanist": ("C:/Windows/Fonts/calibri.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
    }
    for path in candidates.get(style, candidates["sans"]):
        try:
            return ImageFont.truetype(path, size=size)
        except OSError:
            pass
    return ImageFont.load_default()


def _wrap_lines(
    draw: ImageDraw.ImageDraw,
    text: str,
    font: ImageFont.ImageFont,
    max_width: int,
) -> str:
    wrapped: list[str] = []
    for paragraph in text.splitlines():
        words = paragraph.split()
        if not words:
            wrapped.append("")
            continue
        current = words[0]
        for word in words[1:]:
            candidate = f"{current} {word}"
            if draw.textlength(candidate, font=font) <= max_width:
                current = candidate
            else:
                wrapped.append(current)
                current = word
        wrapped.append(current)
    return "\\n".join(wrapped)


def _draw_centered(
    draw: ImageDraw.ImageDraw,
    text: str,
    y: int,
    *,
    width: int,
    font: ImageFont.ImageFont,
    fill: tuple[int, int, int] = (25, 35, 55),
) -> None:
    text = _wrap_lines(draw, text, font, round(width * 0.72))
    draw.multiline_text(
        (width // 2, y),
        text,
        font=font,
        fill=fill,
        anchor="mm",
        align="center",
        spacing=10,
    )


def _memory_page(
    rng: random.Random,
    index: int,
    year: int,
    *,
    evaluation: bool = False,
) -> tuple[Image.Image, dict[str, Any]]:
    width, height = 1000, 1414
    image = Image.new("RGB", (width, height), (250, 249, 245))
    draw = ImageDraw.Draw(image)
    template = TEMPLATES[index % len(TEMPLATES)]
    font_style = ("sans", "serif", "humanist", "serif", "sans")[index % 5]
    frame_color = ((35, 55, 85), (92, 55, 42), (40, 82, 63), (68, 68, 68), (50, 72, 110))[index % 5]
    if index % 2:
        draw.rectangle((35, 35, width - 35, height - 35), outline=frame_color, width=2)
        draw.rectangle((52, 52, width - 52, height - 52), outline=frame_color, width=1)
    else:
        draw.rectangle((45, 45, width - 45, height - 45), outline=frame_color, width=4)
    draw.ellipse((480, 52, 520, 92), outline=frame_color, width=3)
    draw.line((489, 82, 500, 61, 511, 82, 489, 82), fill=frame_color, width=2)
    _draw_centered(draw, "UNIVERSITÉ — DOCUMENT SYNTHÉTIQUE", 125, width=width, font=_font(27, font_style), fill=frame_color)
    _draw_centered(draw, "MASTER 1 — INFORMATIQUE", 180, width=width, font=_font(24, font_style), fill=frame_color)
    _draw_centered(draw, "MÉMOIRE DE FIN D'ÉTUDES", 260, width=width, font=_font(34, font_style), fill=frame_color)

    title_pool = FIELD_EVAL_TITLES if evaluation else MEMORY_TITLES
    first_names = FIELD_EVAL_FIRST_NAMES if evaluation else FIRST_NAMES
    last_names = FIELD_EVAL_LAST_NAMES if evaluation else LAST_NAMES
    title = rng.choice(title_pool)
    evaluation_index = index - 1001
    if evaluation:
        title = f"{title} — étude {evaluation_index + 1:03d}"
    title_y = round(height * template["title_y"])
    _draw_centered(draw, title, title_y, width=width, font=_font(32, font_style), fill=frame_color)

    if evaluation:
        first = first_names[evaluation_index % len(first_names)]
        last = last_names[evaluation_index // len(first_names)]
    else:
        first = rng.choice(first_names)
        last = rng.choice(last_names)
    author = f"{first} {last} (nom fictif)"
    authors_y = round(height * template["authors_y"])
    _draw_centered(draw, f"Présenté par\n{author}", authors_y, width=width, font=_font(27, font_style), fill=frame_color)

    if evaluation:
        supervisor_name = (
            f"Dr. {first_names[evaluation_index // len(first_names)]} "
            f"{last_names[evaluation_index % len(last_names)]}"
        )
    else:
        supervisor_name = f"Dr. {rng.choice(first_names)} {rng.choice(last_names)}"
    supervisor = f"Encadré par\n{supervisor_name}"
    supervisors_y = round(height * template["supervisors_y"])
    _draw_centered(draw, supervisor, supervisors_y, width=width, font=_font(24, font_style), fill=frame_color)

    year_y = round(height * template["year_y"])
    _draw_centered(draw, str(year), year_y, width=width, font=_font(30, font_style), fill=frame_color)

    # Apply mild synthetic scan artifacts without using a real person's document.
    if index % 4 == 0:
        image = image.rotate(rng.uniform(-3.0, 3.0), fillcolor=(235, 234, 230))
    if index % 5 == 0:
        shadow = Image.new("RGBA", image.size, (0, 0, 0, 0))
        ImageDraw.Draw(shadow).rectangle((0, 0, 34, height), fill=(20, 20, 20, 22))
        image = Image.alpha_composite(image.convert("RGBA"), shadow).convert("RGB")
    if index % 7 == 0:
        draw = ImageDraw.Draw(image)
        draw.ellipse((820, 200, 890, 280), fill=(238, 236, 230))
    if index % 9 == 0:
        image = ImageOps.grayscale(image).convert("RGB")

    # Boxes are template approximations and are explicitly synthetic labels.
    boxes = [
        {"label": "titre", "bbox": [0.12, 0.20, 0.88, 0.44]},
        {"label": "auteurs", "bbox": [0.18, template["authors_y"] - 0.07, 0.82, template["authors_y"] + 0.07]},
        {"label": "encadrants", "bbox": [0.15, template["supervisors_y"] - 0.07, 0.85, template["supervisors_y"] + 0.08]},
        {"label": "annee", "bbox": [0.32, template["year_y"] - 0.04, 0.68, template["year_y"] + 0.04]},
    ]
    transcription = (
        f"Université document synthétique\nMaster 1 Informatique\n"
        f"Mémoire de fin d'études\n{title}\nPrésenté par {author}\n"
        f"{supervisor}\n{year}"
    )
    return image, {
        "boxes": boxes,
        "transcription": transcription,
        "fields": {"titre": title, "auteurs": [author], "encadrants": [supervisor_name], "annee": year},
    }


def _noise_page(rng: random.Random, index: int) -> tuple[Image.Image, dict[str, Any]]:
    width, height = 1000, 1414
    image = Image.new("RGB", (width, height), (255, 255, 255))
    draw = ImageDraw.Draw(image)
    title = rng.choice(NOISE_TITLES)
    _draw_centered(draw, title, 125, width=width, font=_font(34))
    lines = [
        f"Document de démonstration numéro {index:03d}",
        "Contenu synthétique sans données réelles.",
        "Cette page sert uniquement de classe bruit.",
        "Exemple de ligne pour le test du pipeline.",
    ]
    for row, text in enumerate(lines):
        draw.text((100, 260 + row * 75), text, font=_font(24), fill=(35, 35, 35))
    for row in range(12):
        y = 650 + row * 45
        draw.line((90, y, 900, y), fill=(190, 195, 205), width=2)
    return image, {
        "boxes": [],
        "transcription": title + "\n" + "\n".join(lines),
        "fields": {"titre": "", "auteurs": [], "encadrants": [], "annee": None},
    }


def _allocate_quotas(group_sizes: dict[int | None, int], target: int) -> dict[int | None, int]:
    total = sum(group_sizes.values())
    if total == 0:
        return {key: 0 for key in group_sizes}
    quotas = {key: size * target / total for key, size in group_sizes.items()}
    allocated = {key: int(value) for key, value in quotas.items()}
    remainder = target - sum(allocated.values())
    order = sorted(
        group_sizes,
        key=lambda key: (-(quotas[key] - allocated[key]), str(key)),
    )
    for key in order[:remainder]:
        allocated[key] += 1
    return allocated


def _assign_splits(
    memory_ids: list[int],
    other_ids: list[int],
    seed: int,
    memory_years: dict[int, int],
) -> dict[int, str]:
    rng = random.Random(seed)
    result: dict[int, str] = {}
    memory_strata: dict[int | None, list[int]] = {}
    for doc_id in memory_ids:
        memory_strata.setdefault(memory_years[doc_id], []).append(doc_id)
    strata = [memory_strata, {None: list(other_ids)}]
    for groups in strata:
        target = round(sum(map(len, groups.values())) * 0.15)
        quotas = _allocate_quotas({key: len(ids) for key, ids in groups.items()}, target)
        for key, ids in sorted(groups.items(), key=lambda item: str(item[0])):
            shuffled = list(ids)
            rng.shuffle(shuffled)
            test_count = quotas[key]
            validation_count = quotas[key]
            if test_count + validation_count > len(shuffled):
                raise ValueError("Each class/year stratum needs train, validation and test pages")
            for doc_id in shuffled[:test_count]:
                result[doc_id] = "test"
            for doc_id in shuffled[test_count : test_count + validation_count]:
                result[doc_id] = "validation"
            for doc_id in shuffled[test_count + validation_count :]:
                result[doc_id] = "train"
    return result


def generate_dataset(
    root: str | Path,
    *,
    count: int = 200,
    memory_count: int = 150,
    seed: int = 20261209,
    password: str | None = None,
    public_hash_path: str | Path = "docs/test_archive.sha256",
) -> dict[str, Any]:
    """Create train/validation files and an AES-256-GCM-sealed test archive."""
    if count < 10 or not 0 < memory_count < count:
        raise ValueError("Require count >= 10 and 0 < memory_count < count")
    root = Path(root)
    image_root = root / "images"
    image_root.mkdir(parents=True, exist_ok=True)
    # A changed seed may move former train images into the sealed split. Remove only
    # prior files generated by this script so stale pages cannot leak into inference.
    for existing in image_root.glob("SYN_[MA]_[0-9][0-9][0-9][0-9].jpg"):
        existing.unlink()
    if password is None:
        password = getpass("Mot de passe à remettre à l'enseignante pour le test scellé : ")
        confirm = getpass("Confirmer le mot de passe : ")
        if password != confirm:
            raise ValueError("The passwords do not match")
    if len(password) < 12:
        raise ValueError("Use a password of at least 12 characters")

    rng = random.Random(seed)
    memory_ids = list(range(memory_count))
    other_ids = list(range(memory_count, count))
    year_rng = random.Random(seed + 1)
    memory_year_values = [2023 + (index % 4) for index in range(memory_count)]
    year_rng.shuffle(memory_year_values)
    memory_years = dict(zip(memory_ids, memory_year_values))
    splits = _assign_splits(memory_ids, other_ids, seed, memory_years)
    public_docs: list[dict[str, Any]] = []
    public_annotations: list[dict[str, Any]] = []
    sealed_docs: list[dict[str, Any]] = []
    sealed_annotations: list[dict[str, Any]] = []
    sealed_images: list[tuple[str, bytes]] = []

    for index in range(count):
        is_memory = index < memory_count
        doc_id = f"SYN_{'M' if is_memory else 'A'}_{index + 1:04d}"
        image, annotation = (
            _memory_page(rng, index, memory_years[index])
            if is_memory
            else _noise_page(rng, index)
        )
        buffer = io.BytesIO()
        image.save(buffer, format="JPEG", quality=92)
        image_bytes = buffer.getvalue()
        relative_path = f"images/{doc_id}.jpg"
        document = {
            "doc_id": doc_id,
            "path": relative_path,
            "split": splits[index],
            "type_reel": "memoire" if is_memory else "autre",
            "source_type": "synthetic",
        }
        annotated = {"doc_id": doc_id, **annotation}

        if splits[index] == "test":
            sealed_docs.append(document)
            sealed_annotations.append(annotated)
            sealed_images.append((relative_path, image_bytes))
        else:
            (image_root / f"{doc_id}.jpg").write_bytes(image_bytes)
            public_docs.append(document)
            public_annotations.append(annotated)

    archive_dir = root / "sealed"
    archive_dir.mkdir(parents=True, exist_ok=True)
    archive_path = archive_dir / "test_set.aes.zip"
    archive_entries = {name: content for name, content in sealed_images}
    archive_entries["documents.test.json"] = json.dumps(
        sealed_docs, ensure_ascii=False, indent=2
    ).encode("utf-8")
    archive_entries["annotations.test.json"] = json.dumps(
        sealed_annotations, ensure_ascii=False, indent=2
    ).encode("utf-8")
    digest = write_encrypted_zip(archive_path, archive_entries, password)
    with read_encrypted_zip(archive_path, password) as verified:
        if set(verified.namelist()) != set(archive_entries):
            raise RuntimeError("Sealed test ZIP has missing or unexpected entries")
        for name in archive_entries:
            verified.read(name)
    metadata_dir = root / "metadata"
    metadata_dir.mkdir(parents=True, exist_ok=True)
    (metadata_dir / "test_archive.sha256").write_text(
        f"{digest}  test_set.aes.zip\n",
        encoding="ascii",
    )
    public_hash = Path(public_hash_path)
    public_hash.parent.mkdir(parents=True, exist_ok=True)
    public_hash.write_text(f"{digest}  {archive_path.name}\n", encoding="ascii")
    write_json(root / "documents.json", public_docs)
    write_json(root / "annotations.json", public_annotations)
    all_docs = public_docs + sealed_docs
    all_annotations = public_annotations + sealed_annotations
    annotation_by_id = {row["doc_id"]: row for row in all_annotations}
    stats = {
        "source_type": "synthetic",
        "total_pages": count,
        "memory_covers": memory_count,
        "noise_pages": count - memory_count,
        "annotated_memory_covers": sum(
            row["type_reel"] == "memoire" for row in all_docs
        ),
        "public_train_validation_pages": len(public_docs),
        "sealed_test_pages": len(sealed_docs),
        "split_counts": {
            split: sum(row["split"] == split for row in all_docs)
            for split in ("train", "validation", "test")
        },
        "test_by_class": {
            label: sum(
                row["type_reel"] == label and row["split"] == "test"
                for row in all_docs
            )
            for label in ("memoire", "autre")
        },
        "test_by_memory_year": {
            str(year): sum(
                row["split"] == "test"
                and row["type_reel"] == "memoire"
                and annotation_by_id[row["doc_id"]]["fields"]["annee"] == year
                for row in all_docs
            )
            for year in sorted(
                {
                    annotation["fields"]["annee"]
                    for annotation in all_annotations
                    if annotation["fields"]["annee"] is not None
                }
            )
        },
        "interannotator_agreement": (
            "not_applicable: generated synthetic ground truth; no human agreement claimed"
        ),
        "sealed_archive_sha256": digest,
    }
    write_json(root / "dataset_stats.json", stats)
    return {
        "total": count,
        "train_validation": len(public_docs),
        "sealed_test": len(sealed_docs),
        "archive": str(archive_path),
        "sha256": digest,
        "public_hash": str(public_hash),
        "password_stored": False,
    }


def generate_field_evaluation(
    root: str | Path,
    *,
    seed: int = 20261210,
    password: str | None = None,
    public_hash_path: str | Path = "docs/field_eval_archive.sha256",
) -> dict[str, Any]:
    """Create 100 held-out synthetic memory covers, encrypted without plaintext files."""
    if password is None:
        password = getpass("Mot de passe du lot indépendant de 100 couvertures : ")
        confirm = getpass("Confirmer le mot de passe : ")
        if password != confirm:
            raise ValueError("The passwords do not match")
    if len(password) < 12:
        raise ValueError("Use a password of at least 12 characters")

    root = Path(root)
    archive_path = root / "sealed" / "field_eval_100.aes.zip"
    archive_path.parent.mkdir(parents=True, exist_ok=True)
    rng = random.Random(seed)
    years = [2023 + (index % 4) for index in range(100)]
    random.Random(seed + 1).shuffle(years)
    documents: list[dict[str, Any]] = []
    annotations: list[dict[str, Any]] = []
    images: list[tuple[str, bytes]] = []

    for index, year in enumerate(years):
        doc_id = f"EVAL_M_{index + 1:04d}"
        image, annotation = _memory_page(rng, 1001 + index, year, evaluation=True)
        buffer = io.BytesIO()
        image.save(buffer, format="JPEG", quality=92)
        relative_path = f"images/{doc_id}.jpg"
        images.append((relative_path, buffer.getvalue()))
        documents.append({
            "doc_id": doc_id,
            "path": relative_path,
            "split": "test",
            "type_reel": "memoire",
            "source_type": "synthetic",
        })
        annotations.append({"doc_id": doc_id, **annotation})

    field_entries = {name: content for name, content in images}
    field_entries["documents.test.json"] = json.dumps(
        documents, ensure_ascii=False, indent=2
    ).encode("utf-8")
    field_entries["annotations.test.json"] = json.dumps(
        annotations, ensure_ascii=False, indent=2
    ).encode("utf-8")
    digest = write_encrypted_zip(archive_path, field_entries, password)
    with read_encrypted_zip(archive_path, password) as check:
        if len(check.namelist()) != 102:
            raise RuntimeError("Field evaluation archive must contain 100 pages and two manifests")
        for name in field_entries:
            check.read(name)
    public_hash = Path(public_hash_path)
    public_hash.parent.mkdir(parents=True, exist_ok=True)
    public_hash.write_text(f"{digest}  {archive_path.name}\n", encoding="ascii")
    write_json(
        root / "dataset_stats.json",
        {
            "source_type": "synthetic",
            "pages": len(documents),
            "memory_covers": len(documents),
            "titles_unique": True,
            "author_names_unique": True,
            "supervisor_names_unique": True,
            "vocabulary_pool_distinct_from_training": True,
            "training_or_validation_use": 0,
            "interannotator_agreement": "not_applicable: generated synthetic ground truth",
            "archive_sha256": digest,
        },
    )
    return {
        "pages": len(documents),
        "memory_covers": len(documents),
        "source_type": "synthetic",
        "archive": str(archive_path),
        "sha256": digest,
        "public_hash": str(public_hash),
        "password_stored": False,
        "written_plaintext_images": 0,
    }
