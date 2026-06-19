"""Server-side session memory with TTL."""

from __future__ import annotations

import time
from dataclasses import dataclass, field

from ..config import settings


@dataclass
class SessionState:
    """State stored for a single user session."""

    messages: list[dict[str, str]] = field(default_factory=list)
    last_rewritten_query: str | None = None
    last_access: float = field(default_factory=time.time)

    def touch(self) -> None:
        self.last_access = time.time()

    def add_message(self, role: str, content: str) -> None:
        self.messages.append({"role": role, "content": content})
        # Keep only the most recent turns
        max_turns = settings.session_max_history
        max_messages = max_turns * 2
        if len(self.messages) > max_messages:
            self.messages = self.messages[-max_messages:]
        self.touch()

    def get_history_text(self, n_turns: int = 3) -> str:
        """Return recent conversation history as a formatted string."""
        recent = self.messages[-(n_turns * 2) :]
        lines = []
        for msg in recent:
            role = "User" if msg.get("role") == "user" else "Assistant"
            lines.append(f"{role}: {msg.get('content', '')}")
        return "\n".join(lines)


class SessionMemoryStore:
    """In-memory session store with lazy TTL cleanup."""

    def __init__(self, ttl_seconds: int | None = None):
        self.ttl = ttl_seconds or settings.session_ttl_seconds
        self._store: dict[str, SessionState] = {}

    def _cleanup(self) -> None:
        from .checkpointer import session_checkpointer

        now = time.time()
        expired = [
            sid for sid, state in self._store.items()
            if now - state.last_access > self.ttl
        ]
        for sid in expired:
            session_checkpointer.delete_thread(sid)
            del self._store[sid]

    def get(self, session_id: str) -> SessionState:
        self._cleanup()
        if session_id not in self._store:
            self._store[session_id] = SessionState()
        state = self._store[session_id]
        state.touch()
        return state

    def save(self, session_id: str, state: SessionState) -> None:
        state.touch()
        self._store[session_id] = state


# Global singleton store
session_store = SessionMemoryStore()
