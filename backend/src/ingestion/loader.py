"""Load FAQ JSON files and convert Q&A pairs into LangChain Documents."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from bs4 import BeautifulSoup
from langchain_core.documents import Document

from ..config import RAW_DATA_DIR


def _strip_html(raw: str) -> str:
    """Remove HTML tags and normalize whitespace."""
    text = BeautifulSoup(raw, "html.parser").get_text(separator=" ")
    return " ".join(text.split())


_SLUG_RE = re.compile(r"[^a-z0-9]+")


def _slugify(raw: str) -> str:
    """Normalize a slug for use in a URL path segment.

    Rules:
    - Lowercase
    - Remove apostrophes
    - Replace any run of non-alphanumeric characters with a single '-'
    - Collapse multiple consecutive '-' and trim leading/trailing '-'
    """
    text = raw.lower().replace("'", "").replace("’", "")
    text = _SLUG_RE.sub("-", text)
    text = text.strip("-")
    return text


def _faq_link(t_slug: str, q_slug: str) -> str:
    """Return the canonical GoldenPi FAQ page URL."""
    return f"https://goldenpi.com/faq/{_slugify(t_slug)}/{_slugify(q_slug)}"


def _normalize_qa(
    topic: str, t_slug: str, qa: dict[str, Any], source_file: str
) -> Document:
    """Create a Document from a single Q&A item."""
    question = qa.get("question", "").strip()
    answer = _strip_html(qa.get("answer", ""))
    q_slug = qa.get("q_slug", "").strip()
    meta_tags = qa.get("meta_tags", "").strip()
    meta_desc = qa.get("meta_desc", "").strip()

    page_content = f"Question: {question}\nAnswer: {answer}"

    return Document(
        page_content=page_content,
        metadata={
            "topic": topic,
            "t_slug": _slugify(t_slug),
            "question": question,
            "q_slug": _slugify(q_slug),
            "link": _faq_link(t_slug, q_slug),
            "meta_tags": meta_tags,
            "meta_desc": meta_desc,
            "source_file": source_file,
        },
    )


def load_faq_documents(data_dir: Path | None = None) -> list[Document]:
    """Load all FAQ JSON files in the data directory."""
    data_dir = data_dir or RAW_DATA_DIR
    documents: list[Document] = []

    for json_file in sorted(data_dir.glob("*.json")):
        with open(json_file, "r", encoding="utf-8") as fh:
            data = json.load(fh)

        if not isinstance(data, list):
            continue

        for topic_block in data:
            topic = topic_block.get("topic", "").strip()
            t_slug = topic_block.get("t_slug", "").strip()
            qna_list = topic_block.get("qna", [])

            for qa in qna_list:
                documents.append(
                    _normalize_qa(topic, t_slug, qa, json_file.name)
                )

    return documents


def count_documents(documents: list[Document]) -> dict[str, int]:
    """Return count stats by source file."""
    stats: dict[str, int] = {}
    for doc in documents:
        source = doc.metadata.get("source_file", "unknown")
        stats[source] = stats.get(source, 0) + 1
    return stats
