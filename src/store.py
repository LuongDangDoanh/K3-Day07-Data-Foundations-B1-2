from __future__ import annotations

import re
from typing import Any, Callable

from .chunking import _dot
from .embeddings import _mock_embed
from .models import Document

_STOPWORDS = {
    "a", "an", "and", "các", "cái", "của", "cũng", "có", "có thể", "cho", "chúng", "chưa",
    "cách", "đã", "đang", "để", "đi", "điều", "đó", "giữa", "học", "khi", "là", "một",
    "nào", "nhà", "nhưng", "nhiều", "nếu", "như", "qua", "sau", "sinh", "tại", "thì",
    "thông", "trên", "trong", "từ", "và", "vào", "với", "này", "nhiều", "các",
}


def _tokenize(text: str) -> list[str]:
    if not text:
        return []
    tokens = re.findall(r"[a-zA-Z0-9À-ỹ]+", text.lower())
    return [token for token in tokens if len(token) > 1 and token not in _STOPWORDS]


def _keyword_overlap_score(query: str, text: str) -> float:
    query_tokens = set(_tokenize(query))
    if not query_tokens:
        return 0.0
    text_tokens = set(_tokenize(text))
    if not text_tokens:
        return 0.0
    return len(query_tokens & text_tokens) / len(query_tokens)


class EmbeddingStore:
    """
    A vector store for text chunks.

    Tries to use ChromaDB if available; falls back to an in-memory store.
    The embedding_fn parameter allows injection of mock embeddings for tests.
    """

    def __init__(
        self,
        collection_name: str = "documents",
        embedding_fn: Callable[[str], list[float]] | None = None,
    ) -> None:
        self._embedding_fn = embedding_fn or _mock_embed
        self._collection_name = collection_name
        self._use_chroma = False
        self._store: list[dict[str, Any]] = []
        self._collection = None
        self._next_index = 0

        try:
            import chromadb  # noqa: F401

            self._use_chroma = True
            self._collection = None
        except Exception:
            self._use_chroma = False
            self._collection = None

    def _make_record(self, doc: Document) -> dict[str, Any]:
        metadata = dict(doc.metadata or {})
        metadata.setdefault("doc_id", doc.id)
        return {
            "id": doc.id,
            "content": doc.content,
            "metadata": metadata,
            "embedding": self._embedding_fn(doc.content),
        }

    def _search_records(self, query: str, records: list[dict[str, Any]], top_k: int) -> list[dict[str, Any]]:
        if not records:
            return []

        query_embedding = self._embedding_fn(query)
        scored = []
        for record in records:
            embedding_score = _dot(query_embedding, record["embedding"])
            content_score = _keyword_overlap_score(query, record.get("content", ""))
            metadata_text = " ".join(
                str(value)
                for value in record.get("metadata", {}).values()
                if value is not None and str(value).strip()
            )
            metadata_score = _keyword_overlap_score(query, metadata_text)
            combined_score = embedding_score + 0.45 * content_score + 0.25 * metadata_score
            scored.append({**record, "score": combined_score})

        scored.sort(key=lambda item: item["score"], reverse=True)
        return scored[:top_k]

    def add_documents(self, docs: list[Document]) -> None:
        """
        Embed each document's content and store it.

        For ChromaDB: use collection.add(ids=[...], documents=[...], embeddings=[...])
        For in-memory: append dicts to self._store
        """
        for doc in docs:
            record = self._make_record(doc)
            self._store.append(record)
            self._next_index += 1

    def search(self, query: str, top_k: int = 5) -> list[dict[str, Any]]:
        """
        Find the top_k most similar documents to query.

        For in-memory: compute dot product of query embedding vs all stored embeddings.
        """
        return self._search_records(query, list(self._store), top_k)

    def get_collection_size(self) -> int:
        """Return the total number of stored chunks."""
        return len(self._store)

    def search_with_filter(self, query: str, top_k: int = 3, metadata_filter: dict = None) -> list[dict]:
        """
        Search with optional metadata pre-filtering.

        First filter stored chunks by metadata_filter, then run similarity search.
        """
        if metadata_filter:
            filtered_records = [
                record
                for record in self._store
                if all(record.get("metadata", {}).get(key) == value for key, value in metadata_filter.items())
            ]
        else:
            filtered_records = list(self._store)

        return self._search_records(query, filtered_records, top_k)

    def delete_document(self, doc_id: str) -> bool:
        """
        Remove all chunks belonging to a document.

        Returns True if any chunks were removed, False otherwise.
        """
        remaining = []
        removed = False
        for record in self._store:
            metadata = record.get("metadata", {})
            if metadata.get("doc_id") == doc_id or record.get("id") == doc_id:
                removed = True
                continue
            remaining.append(record)

        self._store = remaining
        return removed
