"""LangGraph ReAct agent for bond + mixed queries with injected FAQ context."""

from __future__ import annotations

from typing import Any, AsyncGenerator

from langchain_core.messages import BaseMessage, SystemMessage, ToolMessage
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent

from ..config import settings
from ..embeddings.factory import get_embeddings
from ..logging_config import get_logger
from ..mcp.manager import mcp_manager
from ..retrieval.prompts import AGENT_SYSTEM_PROMPT
from ..vectorstore.factory import get_vector_store
from .checkpointer import session_checkpointer
from .memory import SessionState
from .rewrite import rewrite_query


logger = get_logger("agents.bond_agent")

BOND_TOOL_NAMES = {
    "goldenpi_list_bonds",
    "goldenpi_search_bonds",
    "goldenpi_get_bond_details",
}


def _retrieve_faq_context(question: str) -> str:
    """Retrieve top-k FAQ docs and return formatted context for the agent."""
    embeddings = get_embeddings()
    vector_store = get_vector_store(embeddings)
    docs = vector_store.similarity_search(question, k=settings.retriever_k)

    seen = set()
    for doc in docs:
        topic = doc.metadata.get("topic", "")
        q = doc.metadata.get("question", "")
        key = (topic, q)
        if key not in seen and (topic or q):
            seen.add(key)

    parts = []
    for i, doc in enumerate(docs, 1):
        topic = doc.metadata.get("topic", "General")
        q = doc.metadata.get("question", "")
        link = doc.metadata.get("link", "")
        parts.append(
            f"[{i}] Topic: {topic}\nQuestion: {q}\nLink: {link}\nAnswer: {doc.page_content}"
        )

    context = "\n\n".join(parts) if parts else "No relevant FAQ entries found."
    return context


def _build_agent_prompt(faq_context: str):
    """Return a prompt callable that injects FAQ context into the system message."""

    def _prompt(state: dict[str, Any]) -> list[BaseMessage]:
        return [
            SystemMessage(content=AGENT_SYSTEM_PROMPT.format(faq_context=faq_context)),
            *state["messages"],
        ]

    return _prompt


class BondAgent:
    """Agent that uses injected FAQ context plus GoldenPi bond tools."""

    async def stream(
        self,
        question: str,
        state: SessionState,
        session_id: str,
    ) -> AsyncGenerator[dict[str, Any], None]:
        """Retrieve FAQ context and stream agent events using a persistent checkpoint."""
        # Rewrite into standalone query.
        try:
            faq_question = await rewrite_query(question, state)
            logger.info("Rewritten query: %r -> %r", question, faq_question)
        except Exception:
            logger.exception("Query rewriting failed, using original query")
            faq_question = question

        # Retrieve FAQ context up front; links are included in the context for the LLM to use.
        faq_context = _retrieve_faq_context(faq_question)

        # Reuse MCP tools loaded at application startup.
        mcp_tools = mcp_manager.get_tools()

        llm = ChatOpenAI(
            model=settings.openai_model,
            api_key=settings.openai_api_key,
            streaming=True,
            temperature=0.2,
        )

        agent = create_react_agent(
            model=llm,
            tools=mcp_tools,
            prompt=_build_agent_prompt(faq_context),
            checkpointer=session_checkpointer.saver,
        )

        inputs = {"messages": [("human", question)]}
        config = {"configurable": {"thread_id": session_id}}

        last_tool_name: str | None = None

        async for event in agent.astream_events(inputs, config, version="v2"):
            kind = event.get("event")
            name = event.get("name", "")
            data = event.get("data", {})

            if kind == "on_tool_start":
                last_tool_name = name
                tool_args = data.get("input", {})
                yield {
                    "event": "tool_call",
                    "data": {"tool": name, "args": tool_args},
                }

            elif kind == "on_tool_end":
                raw_output = data.get("output")
                if isinstance(raw_output, ToolMessage):
                    output_text = str(raw_output.content)
                else:
                    output_text = str(raw_output) if raw_output is not None else ""

                yield {
                    "event": "tool_result",
                    "data": {"tool": last_tool_name, "result": output_text},
                }

            elif kind == "on_chat_model_stream":
                chunk = data.get("chunk")
                if chunk and chunk.content:
                    yield {"event": "token", "data": {"token": chunk.content}}
