"""Local file storage for uploads. Swap with an S3/GCS implementation of the same interface."""
from __future__ import annotations

import uuid
from abc import ABC, abstractmethod
from pathlib import Path

from app.core.config import settings
from app.core.exceptions import ValidationAppError

MAGIC = {
    b"\x89PNG\r\n\x1a\n": "image/png",
    b"\xff\xd8\xff": "image/jpeg",
    b"RIFF": "image/webp",
}
EXT = {"image/png": ".png", "image/jpeg": ".jpg", "image/webp": ".webp"}


def sniff_image_type(data: bytes) -> str | None:
    for sig, mime in MAGIC.items():
        if data.startswith(sig):
            if mime == "image/webp" and data[8:12] != b"WEBP":
                continue
            return mime
    return None


def validate_image(data: bytes, declared_type: str | None) -> str:
    max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
    if not data:
        raise ValidationAppError("Uploaded file is empty")
    if len(data) > max_bytes:
        raise ValidationAppError(f"File exceeds {settings.MAX_UPLOAD_SIZE_MB} MB limit")
    real = sniff_image_type(data)
    allowed = settings.allowed_image_types_list
    if real is None or real not in allowed:
        raise ValidationAppError(f"Unsupported image type. Allowed: {', '.join(allowed)}")
    if declared_type and declared_type not in allowed:
        raise ValidationAppError(f"Declared content type {declared_type} not allowed")
    return real


class StorageBackend(ABC):
    @abstractmethod
    def save(self, data: bytes, user_id: int, content_type: str) -> str: ...

    @abstractmethod
    def load(self, ref: str) -> bytes: ...

    @abstractmethod
    def delete(self, ref: str) -> None: ...

    @abstractmethod
    def local_path(self, ref: str) -> Path | None: ...


class LocalStorage(StorageBackend):
    def __init__(self, root: str | None = None):
        self.root = Path(root or settings.UPLOAD_DIR).resolve()
        self.root.mkdir(parents=True, exist_ok=True)

    def _resolve(self, ref: str) -> Path:
        p = (self.root / ref).resolve()
        if self.root not in p.parents:
            raise ValidationAppError("Invalid storage reference")
        return p

    def save(self, data: bytes, user_id: int, content_type: str) -> str:
        rel = Path(f"user_{user_id}") / f"{uuid.uuid4().hex}{EXT.get(content_type, '.bin')}"
        target = self._resolve(rel.as_posix())
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        return rel.as_posix()

    def load(self, ref: str) -> bytes:
        return self._resolve(ref).read_bytes()

    def delete(self, ref: str) -> None:
        p = self._resolve(ref)
        if p.exists():
            p.unlink()

    def local_path(self, ref: str) -> Path | None:
        p = self._resolve(ref)
        return p if p.exists() else None


def get_storage() -> StorageBackend:
    return LocalStorage()
