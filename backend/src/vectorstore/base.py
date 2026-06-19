"""Vector store protocol / abstract interface."""

from __future__ import annotations

from typing import Any, Protocol, runtime_checkable

from langchain_core.documents import Document


@runtime_checkable
class VectorStore(Protocol):
    """Protocol that all vector store implementations must satisfy."""

    def add_documents(self, documents: list[Document], **kwargs: Any) -> None:
        """Add documents to the store."""
        ...

    def similarity_search(
        self, query: str, k: int = 5, **kwargs: Any
    ) -> list[Document]:
        """Return the k most similar documents."""
        ...

    def as_retriever(self, **kwargs: Any) -> Any:
        """Return a LangChain retriever."""
        ...
