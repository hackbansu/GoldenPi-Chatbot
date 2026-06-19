"""FastAPI application with streaming chat endpoint."""

from __future__ import annotations

import json
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, AsyncGenerator

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles

from ..agents.bond_agent import BondAgent
from ..agents.memory import session_store
from ..config import settings
from ..logging_config import get_logger, setup_logging
from ..mcp.manager import mcp_manager
from .models import ChatRequest, HealthResponse


logger = get_logger("api.main")


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Application lifespan: configure logging, load MCP tools, cleanup on shutdown."""
    setup_logging()
    logger.info("Starting GoldenPi FAQ RAG server")

    # Load MCP tools at startup. If this fails, the application exits.
    await mcp_manager.connect(allowed_tools={"goldenpi_list_bonds", "goldenpi_search_bonds", "goldenpi_get_bond_details"})
    logger.info("MCP connection established and tools loaded")

    yield

    logger.info("Shutting down GoldenPi FAQ RAG server")
    await mcp_manager.disconnect()


app = FastAPI(title="GoldenPi FAQ RAG", lifespan=lifespan)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Health endpoint
@app.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    return HealthResponse(status="ok")


def _sse_event(event: str, data: dict[str, Any]) -> str:
    """Format a server-sent event."""
    try:
        payload = json.dumps(data)
    except TypeError:
        # Fallback for non-JSON-serializable values (e.g., LangChain messages).
        payload = json.dumps({"raw": str(data)})
    return f"event: {event}\ndata: {payload}\n\n"


async def _stream_agent(
    question: str,
    session_id: str,
    state: Any,
) -> AsyncGenerator[str, None]:
    """Stream an agent response with FAQ context and MCP bond tools."""
    agent = BondAgent()

    async for event in agent.stream(question, state, session_id):
        yield _sse_event(event["event"], event["data"])

    # The agent's final answer is already streamed as tokens.
    # For session memory, we append a placeholder since the client keeps the
    # rendered full answer in its own history.
    state.add_message(
        "assistant",
        "[Answer streamed via agent; see client history for full text.]",
    )

    yield _sse_event("done", {})


@app.post("/chat")
async def chat(request: ChatRequest):
    """Main chat endpoint with SSE streaming."""
    session_id = request.session_id.strip()
    user_message = request.message.strip()

    if not session_id:
        raise HTTPException(status_code=400, detail="session_id is required")
    if not user_message:
        raise HTTPException(status_code=400, detail="message is required")

    state = session_store.get(session_id)

    # Sync client-side history if provided and ours is empty.
    if request.history and not state.messages:
        state.messages = [
            {"role": msg.role, "content": msg.content} for msg in request.history
        ]

    state.add_message("user", user_message)

    async def event_generator() -> AsyncGenerator[str, None]:
        yield _sse_event("rewriting", {"text": "Understanding your question…"})

        async for event in _stream_agent(user_message, session_id, state):
            yield event

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
    )


# Mount static files for the React frontend (production build).
static_dir = Path(__file__).resolve().parents[3] / "frontend" / "dist"
if static_dir.exists():
    app.mount("/", StaticFiles(directory=str(static_dir), html=True), name="static")
