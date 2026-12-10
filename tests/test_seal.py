from __future__ import annotations

import json
import secrets

from archivage.contracts import write_json
from archivage.seal import seal_test_set
from archivage.secure_archive import read_encrypted_zip


PASSWORD = secrets.token_urlsafe(24)


def test_seal_redacts_test_manifests_and_publishes_hash(tmp_path) -> None:
    data = tmp_path / "data"
    (data / "images").mkdir(parents=True)
    (data / "images" / "test.jpg").write_bytes(b"synthetic image bytes")
    documents = [
        {
            "doc_id": "SYN_M_1",
            "path": "images/test.jpg",
            "split": "test",
            "type_reel": "memoire",
            "source_type": "synthetic",
        }
    ]
    annotations = [
        {
            "doc_id": "SYN_M_1",
            "boxes": [],
            "transcription": "synthetic",
            "fields": {
                "titre": "Fictif",
                "auteurs": [],
                "encadrants": [],
                "annee": None,
            },
        }
    ]
    write_json(data / "documents.json", documents)
    write_json(data / "annotations.json", annotations)

    public_hash = tmp_path / "docs" / "test_archive.sha256"
    archive_path = tmp_path / "sealed" / "test_set.aes.zip"
    digest = seal_test_set(
        data,
        archive_path,
        public_hash_path=public_hash,
        password=PASSWORD,
    )

    assert len(digest) == 64
    assert public_hash.read_text(encoding="ascii").startswith(digest)
    assert json.loads((data / "documents.json").read_text(encoding="utf-8")) == []
    assert json.loads((data / "annotations.json").read_text(encoding="utf-8")) == []
    with read_encrypted_zip(archive_path, PASSWORD) as archive:
        assert len(json.loads(archive.read("documents.test.json"))) == 1
        assert archive.read("images/test.jpg") == b"synthetic image bytes"
