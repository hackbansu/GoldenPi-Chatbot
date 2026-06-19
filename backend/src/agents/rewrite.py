"""Standalone query rewriter using conversation history."""

from __future__ import annotations

from langchain_openai import ChatOpenAI

from ..config import settings
from .memory import SessionState
from ..retrieval.prompts import REWRITE_TEMPLATE

def create_rewriter():
    """Return a query rewriter chain."""
    llm = ChatOpenAI(
        model=settings.openai_model,
        api_key=settings.openai_api_key,
        temperature=0.0,
    )
    return REWRITE_TEMPLATE | llm


async def rewrite_query(question: str, state: SessionState) -> str:
    """Rewrite a follow-up question into a standalone query."""
    history_text = state.get_history_text(n_turns=3)

    if not history_text.strip():
        return question

    rewriter = create_rewriter()
    result = await rewriter.ainvoke(
        {"history": history_text, "question": question}
    )
    rewritten = result.content.strip()

    # If the rewriter produced nothing useful, fall back to original.
    if not rewritten or rewritten.lower() in ("none", "n/a"):
        return question

    state.last_rewritten_query = rewritten
    return rewritten
