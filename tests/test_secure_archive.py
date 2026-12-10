from __future__ import annotations

import io
import secrets
import zipfile

import pytest
from cryptography.exceptions import InvalidTag

from archivage.secure_archive import decrypt_payload, encrypt_payload, make_zip, read_encrypted_zip


PASSWORD = secrets.token_urlsafe(24)


def test_authenticated_archive_round_trip_and_wrong_password(tmp_path) -> None:
    payload = make_zip({"documents.test.json": b"[]", "images/page.png": b"synthetic"})
    envelope = encrypt_payload(payload, PASSWORD)
    assert decrypt_payload(envelope, PASSWORD) == payload
    with pytest.raises(InvalidTag):
        decrypt_payload(envelope, secrets.token_urlsafe(24))

    archive_path = tmp_path / "test.aes.zip"
    archive_path.write_bytes(envelope)
    with read_encrypted_zip(archive_path, PASSWORD) as archive:
        assert archive.namelist() == ["documents.test.json", "images/page.png"]
        assert archive.read("images/page.png") == b"synthetic"


def test_envelope_rejects_tampering_and_unsafe_zip_paths() -> None:
    envelope = bytearray(encrypt_payload(make_zip({"safe.txt": b"ok"}), PASSWORD))
    envelope[-1] ^= 1
    with pytest.raises(InvalidTag):
        decrypt_payload(bytes(envelope), PASSWORD)
    with pytest.raises(ValueError, match="Unsafe archive path"):
        make_zip({"../escape.txt": b"no"})
    with pytest.raises(ValueError, match="Unsafe archive path"):
        make_zip({r"C:\private\escape.txt": b"no"})


def test_plain_zip_payload_is_a_valid_zip_file() -> None:
    payload = make_zip({"manifest.json": b"[]"})
    assert zipfile.is_zipfile(io.BytesIO(payload))
