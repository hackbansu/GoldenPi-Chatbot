"""ChromaDB vector store implementation."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings

from .base import VectorStore


class ChromaVectorStore(VectorStore):
    """ChromaDB-backed vector store."""

    def __init__(
        self,
        embedding: Embeddings,
        persist_dir: str | Path,
        collection_name: str = "default",
    ):
        self._embedding = embedding
        self._persist_dir = Path(persist_dir)
        self._collection_name = collection_name
        self._client = Chroma(
            collection_name=collection_name,
            embedding_function=embedding,
            persist_directory=str(self._persist_dir),
        )

    def add_documents(self, documents: list[Document], **kwargs: Any) -> None:
        self._client.add_documents(documents, **kwargs)

    def similarity_search(
        self, query: str, k: int = 5, **kwargs: Any
    ) -> list[Document]:
        return self._client.similarity_search(query, k=k, **kwargs)

    def as_retriever(self, **kwargs: Any) -> Any:
        return self._client.as_retriever(**kwargs)
