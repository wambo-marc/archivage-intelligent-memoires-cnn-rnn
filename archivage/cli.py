"""Command-line interface for data generation, training, inference and evaluation."""

from __future__ import annotations

import argparse
import json
import logging
from pathlib import Path

from .pipeline import process_folder
from .synthetic import generate_dataset, generate_field_evaluation


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="archivage")
    subparsers = parser.add_subparsers(dest="command", required=True)

    generate = subparsers.add_parser("generate-synthetic", help="Generate synthetic data and seal its test split")
    generate.add_argument("--root", default="data/synthetic")
    generate.add_argument("--count", type=int, default=200)
    generate.add_argument("--memory-count", type=int, default=150)
    generate.add_argument("--seed", type=int, default=20261209)
    generate.add_argument("--hash", default="docs/test_archive.sha256")

    field_eval = subparsers.add_parser("generate-field-eval", help="Generate a separate sealed 100-cover field benchmark")
    field_eval.add_argument("--root", default="data/field_eval")
    field_eval.add_argument("--seed", type=int, default=20261210)
    field_eval.add_argument("--hash", default="docs/field_eval_archive.sha256")

    train = subparsers.add_parser("train", help="Train image, GRU and zone-regression models")
    train.add_argument("--data", default="data/synthetic")
    train.add_argument("--models", default="models")
    train.add_argument("--epochs", type=int, default=5)
    train.add_argument("--batch-size", type=int, default=16)
    train.add_argument("--seed", type=int, default=20261209)
    train.add_argument("--device", default=None)
    train.add_argument("--no-pretrained", action="store_true")

    seal = subparsers.add_parser("seal-test", help="Encrypt the test split and redact it from training manifests")
    seal.add_argument("--data", default="data/raw")
    seal.add_argument("--archive", default="data/sealed/test_set.aes.zip")
    seal.add_argument("--hash", default="docs/test_archive.sha256")

    run = subparsers.add_parser("run", help="Process an image folder and write catalogue.csv")
    run.add_argument("--input", required=True)
    run.add_argument("--output", default="outputs/run")
    run.add_argument("--models", default="models")
    run.add_argument(
        "--source-type",
        choices=("archive_autorisee", "public", "synthetic"),
        required=True,
    )
    run.add_argument("--device", default=None)
    run.add_argument("--verbose", action="store_true")

    evaluate = subparsers.add_parser("evaluate", help="Open and evaluate the sealed test archive")
    evaluate.add_argument("--archive", default="data/synthetic/sealed/test_set.aes.zip")
    evaluate.add_argument("--output", default="outputs/evaluation")
    evaluate.add_argument("--models", default="models")

    return parser


def main() -> None:
    args = build_parser().parse_args()
    logging.basicConfig(
        level=logging.INFO if getattr(args, "verbose", False) else logging.WARNING,
        format="%(levelname)s %(message)s",
    )
    if args.command == "generate-synthetic":
        result = generate_dataset(
            Path(args.root),
            count=args.count,
            memory_count=args.memory_count,
            seed=args.seed,
            public_hash_path=args.hash,
        )
    elif args.command == "generate-field-eval":
        result = generate_field_evaluation(
            Path(args.root),
            seed=args.seed,
            public_hash_path=args.hash,
        )
    elif args.command == "train":
        from .train import train_all

        result = train_all(
            args.data,
            args.models,
            epochs=args.epochs,
            batch_size=args.batch_size,
            pretrained=not args.no_pretrained,
            seed=args.seed,
            device_name=args.device,
        )
    elif args.command == "seal-test":
        from .seal import seal_test_set

        digest = seal_test_set(args.data, args.archive, public_hash_path=args.hash)
        result = {"sha256": digest}
    elif args.command == "run":
        result = process_folder(
            args.input,
            args.output,
            model_dir=args.models,
            source_type=args.source_type,
            device_name=args.device,
        )
    else:
        from .evaluate import evaluate_archive

        result = evaluate_archive(args.archive, args.output, model_dir=args.models)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
