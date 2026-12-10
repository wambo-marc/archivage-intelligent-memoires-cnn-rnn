"""Train and evaluate a fresh 100-page field benchmark on a hosted runner."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import secrets
import shutil
import subprocess
import tempfile
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import torch

from archivage.evaluate import evaluate_archive
from archivage.synthetic import generate_field_evaluation
from archivage.train import train_all


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def command_output(command: list[str]) -> str:
    executable = shutil.which(command[0])
    if executable is None:
        return ""
    result = subprocess.run(
        [executable, *command[1:]],
        capture_output=True,
        check=False,
        text=True,
    )
    return result.stdout if result.returncode == 0 else ""


def command_version(command: list[str]) -> str:
    output = command_output(command)
    return output.splitlines()[0] if output else "unavailable"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--epochs", type=int, default=5)
    parser.add_argument("--zone-epochs", type=int, default=100)
    parser.add_argument("--seed", type=int, default=20261212)
    args = parser.parse_args()

    root = Path(__file__).resolve().parents[1]
    data_root = root / "data" / "synthetic"
    model_dir = root / "models"
    result_dir = root / "results" / "sprint-v0.1"
    result_dir.mkdir(parents=True, exist_ok=True)

    documents = json.loads((data_root / "documents.json").read_text(encoding="utf-8"))
    split_counts = {
        split: sum(row.get("split") == split for row in documents)
        for split in ("train", "validation", "test")
    }
    if split_counts != {"train": 140, "validation": 30, "test": 0}:
        raise ValueError(f"Unexpected public manifest split counts: {split_counts}")

    language_lines = command_output(["tesseract", "--list-langs"]).splitlines()
    languages = language_lines[1:] if len(language_lines) > 1 else []
    if not {"eng", "fra"}.issubset(languages):
        raise RuntimeError(f"Tesseract must provide eng and fra; found {languages}")

    started = time.monotonic()
    training_metrics = train_all(
        data_root,
        model_dir,
        epochs=args.epochs,
        zone_epochs=args.zone_epochs,
        batch_size=16,
        pretrained=True,
        seed=20261209,
        device_name="cpu",
    )
    training_seconds = round(time.monotonic() - started, 2)

    field_password = secrets.token_urlsafe(32)
    with tempfile.TemporaryDirectory(prefix="field-eval-") as temporary:
        temporary_root = Path(temporary)
        generation = generate_field_evaluation(
            temporary_root / "field_eval",
            seed=args.seed,
            password=field_password,
            public_hash_path=temporary_root / "field_eval.sha256",
        )
        metrics = evaluate_archive(
            generation["archive"],
            result_dir / "field-evaluation",
            model_dir=model_dir,
            password=field_password,
        )
        if metrics.get("documents") != 100:
            raise ValueError(f"Expected 100 evaluated pages, got {metrics.get('documents')}")

        metadata: dict[str, Any] = {
            "generated_at_utc": datetime.now(UTC).isoformat(),
            "repository": os.environ.get("GITHUB_REPOSITORY"),
            "source_commit": os.environ.get("GITHUB_SHA"),
            "workflow_run_url": (
                f"{os.environ.get('GITHUB_SERVER_URL', 'https://github.com')}/"
                f"{os.environ.get('GITHUB_REPOSITORY', '')}/actions/runs/"
                f"{os.environ.get('GITHUB_RUN_ID', '')}"
            ),
            "environment": {
                "python": platform.python_version(),
                "platform": platform.platform(),
                "torch": torch.__version__,
                "device": "cpu",
                "torch_threads": torch.get_num_threads(),
                "tesseract": command_version(["tesseract", "--version"]),
                "tesseract_languages": languages,
            },
            "training": {
                **training_metrics,
                "training_seconds": training_seconds,
                "pretrained_mobilenet": True,
                "epochs_requested": args.epochs,
                "zone_epochs": args.zone_epochs,
                "batch_size": 16,
                "seed": 20261209,
                "training_source_pages": split_counts["train"],
                "validation_source_pages": split_counts["validation"],
                "sealed_main_test_used": False,
            },
            "field_evaluation": {
                "source_type": "synthetic",
                "pages": 100,
                "seed": args.seed,
                "training_or_validation_use": 0,
                "archive_sha256": generation["sha256"],
                "archive_password_stored": False,
                "metrics": metrics,
            },
            "model_sha256": {
                path.name: sha256_file(path)
                for path in sorted(model_dir.glob("*.pt"))
            },
        }
        (result_dir / "run_metadata.json").write_text(
            json.dumps(metadata, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        (result_dir / "training_metrics.json").write_text(
            json.dumps(training_metrics, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

    print(json.dumps(metadata, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
