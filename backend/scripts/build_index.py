"""Build the FAQ vector index from JSON files."""

from __future__ import annotations

import shutil

from backend.src.config import CHROMA_DIR, RAW_DATA_DIR, settings
from backend.src.embeddings.factory import get_embeddings
from backend.src.ingestion.loader import count_documents, load_faq_documents
from backend.src.vectorstore.chroma import ChromaVectorStore


def main() -> None:
    print("Loading FAQ documents...")
    documents = load_faq_documents(RAW_DATA_DIR)
    stats = count_documents(documents)
    print(f"Loaded {len(documents)} Q&A pairs from {len(stats)} file(s):")
    for source, count in stats.items():
        print(f"  - {source}: {count}")

    if CHROMA_DIR.exists():
        print(f"Removing existing index at {CHROMA_DIR}...")
        shutil.rmtree(CHROMA_DIR)

    print("Embedding and storing documents...")
    embeddings = get_embeddings()
    store = ChromaVectorStore(
        embedding=embeddings,
        persist_dir=settings.chroma_persist_dir,
        collection_name=settings.collection_name,
    )
    store.add_documents(documents)

    print(f"Index built successfully at {CHROMA_DIR}")


if __name__ == "__main__":
    main()
