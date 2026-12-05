"""Optional ChromaDB semantic memory adapter.

The application runs cleanly without ChromaDB (`CHROMA_ENABLED=false` or `chromadb` not installed).
User isolation is enforced via `where={"user_id": user_id}` on every query.
"""
from __future__ import annotations

import logging
from typing import Any

from app.core.config import settings

logger = logging.getLogger(__name__)


class VectorMemoryStore:
    def __init__(self, enabled: bool | None = None, persist_dir: str | None = None):
        self.enabled = settings.CHROMA_ENABLED if enabled is None else enabled
        self.persist_dir = persist_dir or settings.CHROMA_PERSIST_DIR
        self._collection = None
        if self.enabled:
            self._init_client()

    def _init_client(self) -> None:
        try:
            import chromadb  # type: ignore

            client = chromadb.PersistentClient(path=self.persist_dir)
            self._collection = client.get_or_create_collection(name="war_room_memories")
        except Exception as exc:  # noqa: BLE001
            logger.warning("ChromaDB unavailable (%s); semantic memory disabled", exc)
            self.enabled = False
            self._collection = None

    @property
    def available(self) -> bool:
        return self.enabled and self._collection is not None

    def upsert(self, vector_id: str, user_id: int, content: str, metadata: dict[str, Any]) -> bool:
        if not self.available:
            return False
        clean_meta = {k: v for k, v in metadata.items() if isinstance(v, (str, int, float, bool))}
        clean_meta["user_id"] = user_id
        self._collection.upsert(ids=[vector_id], documents=[content], metadatas=[clean_meta])
        return True

    def search(self, user_id: int, query: str, limit: int = 5, memory_type: str | None = None) -> list[dict]:
        if not self.available:
            return []
        where: dict[str, Any] = {"user_id": user_id}
        if memory_type:
            where = {"$and": [{"user_id": user_id}, {"memory_type": memory_type}]}
        res = self._collection.query(query_texts=[query], n_results=limit, where=where)
        ids = (res.get("ids") or [[]])[0]
        docs = (res.get("documents") or [[]])[0]
        metas = (res.get("metadatas") or [[]])[0]
        dists = (res.get("distances") or [[]])[0]
        return [
            {"vector_id": i, "content": d, "metadata": m, "distance": dist}
            for i, d, m, dist in zip(ids, docs, metas, dists, strict=False)
        ]

    def delete(self, vector_id: str) -> None:
        if self.available:
            try:
                self._collection.delete(ids=[vector_id])
            except Exception as exc:  # noqa: BLE001
                logger.warning("Vector delete failed for %s: %s", vector_id, exc)
