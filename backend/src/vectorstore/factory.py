"""Vector store factory."""

from __future__ import annotations

from langchain_core.embeddings import Embeddings

from ..config import settings
from .base import VectorStore
from .chroma import ChromaVectorStore


def get_vector_store(
    embedding: Embeddings | None = None,
    provider: str | None = None,
) -> VectorStore:
    """Return a vector store implementation based on config."""
    provider = provider or settings.vector_store_provider

    if embedding is None:
        from ..embeddings.factory import get_embeddings

        embedding = get_embeddings()

    if provider.lower() == "chroma":
        return ChromaVectorStore(
            embedding=embedding,
            persist_dir=settings.chroma_persist_dir,
            collection_name=settings.collection_name,
        )

    raise ValueError(f"Unsupported vector store provider: {provider}")
