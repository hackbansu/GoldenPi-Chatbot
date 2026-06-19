"""Application configuration via Pydantic Settings."""

from __future__ import annotations

from pathlib import Path

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
CHROMA_DIR = PROCESSED_DATA_DIR / "chroma"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # OpenAI
    openai_api_key: str = Field(..., description="OpenAI API key")
    openai_model: str = Field("gpt-5.4-mini", description="Chat model")
    openai_embedding_model: str = Field(
        "text-embedding-3-small", description="Embedding model"
    )

    # Vector store
    vector_store_provider: str = Field(
        "chroma", description="Vector store provider: chroma, etc."
    )
    chroma_persist_dir: Path = Field(
        default=CHROMA_DIR, description="ChromaDB persistence directory"
    )
    collection_name: str = Field("goldenpi_faqs", description="Vector store collection")

    # Retrieval
    retriever_k: int = Field(5, description="Number of FAQ chunks to retrieve")
    retriever_score_threshold: float | None = Field(
        None, description="Optional similarity score threshold"
    )

    # MCP
    mcp_server_mode: str = Field(
        "stdio",
        description="MCP transport mode: 'stdio' for local subprocess, 'sse' for remote SSE",
    )
    mcp_server_command: str = Field(
        "python,-m,goldenpi-mcp.goldenpi_mcp.server,--transport,stdio",
        description="Command + args to spawn the local MCP server (stdio mode), comma-separated",
    )
    mcp_server_url: str = Field(
        "https://goldenpi-mcp-server.com/sse",
        description="MCP server SSE URL (used when mode=sse)",
    )
    mcp_connect_timeout: float = Field(30.0, description="MCP connection timeout")
    mcp_call_timeout: float = Field(60.0, description="MCP tool call timeout")

    # Session memory
    session_ttl_seconds: int = Field(3600, description="Session memory TTL")
    session_max_history: int = Field(5, description="Max turns to keep in memory")

    # App
    app_host: str = Field("0.0.0.0", description="FastAPI host")
    app_port: int = Field(8000, description="FastAPI port")
    cors_origins: list[str] = Field(
        default_factory=lambda: ["http://localhost:5173", "http://localhost:3000"],
        description="Allowed CORS origins",
    )

    # Logging
    log_level: str = Field("INFO", description="Logging level: DEBUG, INFO, WARNING, ERROR")

    @field_validator("mcp_server_mode")
    @classmethod
    def _validate_mcp_server_mode(cls, value: str) -> str:
        value = value.lower().strip()
        if value not in {"stdio", "sse"}:
            raise ValueError("mcp_server_mode must be 'stdio' or 'sse'")
        return value

    @field_validator("mcp_server_command")
    @classmethod
    def _validate_mcp_server_command(cls, value: str) -> str:
        parts = [part.strip() for part in value.split(",") if part.strip()]
        if not parts:
            raise ValueError("mcp_server_command must contain at least one command part")
        return ",".join(parts)


settings = Settings()
