"""Password-based AES-256-GCM envelope for compressed ZIP payloads."""

from __future__ import annotations

import hashlib
import os
import re
import struct
import zipfile
from io import BytesIO
from pathlib import Path
from pathlib import PurePosixPath
from typing import Mapping

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

MAGIC = b"AMAE1"
ITERATIONS = 600_000
HEADER = struct.Struct(">5sI16s12s")
MIN_ITERATIONS = 100_000
MAX_ITERATIONS = 2_000_000


def _derive_key(password: str, salt: bytes, iterations: int) -> bytes:
    if not isinstance(password, str) or len(password) < 12:
        raise ValueError("Use a password of at least 12 characters")
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(), length=32, salt=salt, iterations=iterations
    )
    return kdf.derive(password.encode("utf-8"))


def encrypt_payload(payload: bytes, password: str) -> bytes:
    salt = os.urandom(16)
    nonce = os.urandom(12)
    header = HEADER.pack(MAGIC, ITERATIONS, salt, nonce)
    key = _derive_key(password, salt, ITERATIONS)
    return header + AESGCM(key).encrypt(nonce, payload, header)


def decrypt_payload(envelope: bytes, password: str) -> bytes:
    if len(envelope) < HEADER.size + 16:
        raise ValueError("Encrypted archive is truncated")
    magic, iterations, salt, nonce = HEADER.unpack(envelope[: HEADER.size])
    if magic != MAGIC:
        raise ValueError("Unsupported encrypted archive format")
    if not MIN_ITERATIONS <= iterations <= MAX_ITERATIONS:
        raise ValueError("Encrypted archive has an unsafe KDF iteration count")
    header = envelope[: HEADER.size]
    return AESGCM(_derive_key(password, salt, iterations)).decrypt(
        nonce, envelope[HEADER.size :], header
    )


def make_zip(entries: Mapping[str, bytes]) -> bytes:
    buffer = BytesIO()
    with zipfile.ZipFile(
        buffer, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6
    ) as archive:
        for name, content in entries.items():
            normalized = name.replace("\\", "/")
            path = PurePosixPath(normalized)
            if (
                normalized.startswith("/")
                or re.match(r"^[A-Za-z]:", normalized)
                or ".." in path.parts
            ):
                raise ValueError(f"Unsafe archive path: {name}")
            archive.writestr(path.as_posix(), content)
    return buffer.getvalue()


def write_encrypted_zip(
    path: str | Path, entries: Mapping[str, bytes], password: str
) -> str:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    payload = encrypt_payload(make_zip(entries), password)
    target.write_bytes(payload)
    return hashlib.sha256(payload).hexdigest()


def read_encrypted_zip(path: str | Path, password: str) -> zipfile.ZipFile:
    payload = decrypt_payload(Path(path).read_bytes(), password)
    return zipfile.ZipFile(BytesIO(payload), "r")


def safe_extract_zip(archive: zipfile.ZipFile, destination: str | Path) -> None:
    root = Path(destination).resolve()
    for info in archive.infolist():
        target = (root / info.filename).resolve()
        if root not in target.parents and target != root:
            raise ValueError(f"Unsafe archive path: {info.filename}")
        if info.is_dir():
            target.mkdir(parents=True, exist_ok=True)
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(archive.read(info))
