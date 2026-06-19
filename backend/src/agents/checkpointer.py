"""LangGraph checkpointer wrapper with TTL-aware cleanup."""

from __future__ import annotations

from langgraph.checkpoint.memory import MemorySaver


class SessionCheckpointer:
    """In-memory LangGraph checkpointer with a thread-delete helper."""

    def __init__(self) -> None:
        self._saver = MemorySaver()

    @property
    def saver(self) -> MemorySaver:
        return self._saver

    def delete_thread(self, session_id: str) -> None:
        """Remove all checkpoints for a session/thread."""
        self._saver.delete_thread(session_id)


# Global singleton checkpointer used by the agent and the session store.
session_checkpointer = SessionCheckpointer()
