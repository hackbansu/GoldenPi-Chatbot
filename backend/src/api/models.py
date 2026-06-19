"""Pydantic models for API requests/responses."""

from __future__ import annotations

from pydantic import BaseModel, Field


class ChatMessage(BaseModel):
    role: str = Field(..., description="user or assistant")
    content: str = Field(..., description="Message content")


class ChatRequest(BaseModel):
    session_id: str = Field(..., description="Unique session identifier")
    message: str = Field(..., description="User message")
    history: list[ChatMessage] = Field(
        default_factory=list, description="Optional full client-side history"
    )


class HealthResponse(BaseModel):
    status: str = "ok"
