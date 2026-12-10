"""Seal a test split with AES-256-GCM and remove its labels from training manifests."""

from __future__ import annotations

import hashlib
import json
from getpass import getpass
from pathlib import Path

from .contracts import (
    read_json_array,
    validate_annotations,
    validate_documents,
    write_json,
)
from .secure_archive import read_encrypted_zip, write_encrypted_zip


def seal_test_set(
    dataset_root: str | Path,
    archive_path: str | Path,
    *,
    documents_name: str = "documents.json",
    annotations_name: str = "annotations.json",
    public_hash_path: str | Path = "docs/test_archive.sha256",
    password: str | None = None,
) -> str:
    root = Path(dataset_root)
    docs_path = root / documents_name
    annotations_path = root / annotations_name
    docs = read_json_array(docs_path)
    annotations = read_json_array(annotations_path)
    validate_documents(docs)
    validate_annotations(annotations)

    test_docs = [row for row in docs if row["split"] == "test"]
    test_ids = {row["doc_id"] for row in test_docs}
    if not test_docs:
        raise ValueError("No test-split documents found")
    annotations_by_id = {row["doc_id"]: row for row in annotations}
    missing = test_ids - annotations_by_id.keys()
    if missing:
        raise ValueError(f"Test documents need annotations for evaluation: {sorted(missing)}")
    test_annotations = [annotations_by_id[doc_id] for doc_id in sorted(test_ids)]

    password = password or getpass("Mot de passe à remettre à l'enseignante : ")
    if len(password) < 12:
        raise ValueError("Use a password of at least 12 characters")

    archive_path = Path(archive_path)
    archive_path.parent.mkdir(parents=True, exist_ok=True)
    entries: dict[str, bytes] = {}
    for row in test_docs:
        relative = Path(row["path"])
        if relative.is_absolute() or ".." in relative.parts:
            raise ValueError(f"Unsafe test image path: {row['path']}")
        source = root / relative
        if not source.is_file():
            raise FileNotFoundError(source)
        entries[relative.as_posix()] = source.read_bytes()
    entries["documents.test.json"] = json.dumps(
        test_docs, ensure_ascii=False, indent=2
    ).encode("utf-8")
    entries["annotations.test.json"] = json.dumps(
        test_annotations, ensure_ascii=False, indent=2
    ).encode("utf-8")
    write_encrypted_zip(archive_path, entries, password)

    # Reopen and read every authenticated member before publishing the hash.
    with read_encrypted_zip(archive_path, password) as check:
        if set(check.namelist()) != set(entries):
            raise RuntimeError("Sealed test archive has missing or unexpected entries")
        for name in entries:
            check.read(name)

    digest = hashlib.sha256(archive_path.read_bytes()).hexdigest()
    sidecar = archive_path.with_suffix(archive_path.suffix + ".sha256")
    sidecar.write_text(f"{digest}  {archive_path.name}\n", encoding="ascii")
    public_hash = Path(public_hash_path)
    public_hash.parent.mkdir(parents=True, exist_ok=True)
    public_hash.write_text(f"{digest}  {archive_path.name}\n", encoding="ascii")

    # Keep only train/validation records in the manifests consumed by model training.
    public_docs = [row for row in docs if row["split"] != "test"]
    public_annotations = [row for row in annotations if row["doc_id"] not in test_ids]
    write_json(docs_path, public_docs)
    write_json(annotations_path, public_annotations)
    return digest


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", default="data/raw")
    parser.add_argument("--archive", default="data/sealed/test_set.aes.zip")
    parser.add_argument("--hash", default="docs/test_archive.sha256")
    args = parser.parse_args()
    digest = seal_test_set(args.data, args.archive, public_hash_path=args.hash)
    print(f"SHA-256: {digest}")


if __name__ == "__main__":
    main()
