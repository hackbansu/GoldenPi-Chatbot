# Multi-stage Dockerfile for GoldenPi FAQ RAG

# ---------- Stage 1: Build frontend ----------
FROM node:20-alpine AS frontend-builder

WORKDIR /app/frontend
COPY frontend/package.json frontend/package-lock.json* ./
RUN npm install

COPY frontend/ ./
RUN npm run build

# ---------- Stage 2: Python backend ----------
FROM python:3.11-slim AS backend

WORKDIR /app

# Install system deps for ChromaDB / build tools
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Install Python deps. The local goldenpi-mcp package must be copied first
# because backend/requirements.txt installs it in editable mode.
COPY backend/requirements.txt ./backend/requirements.txt
COPY goldenpi-mcp ./goldenpi-mcp
RUN pip install --no-cache-dir -r backend/requirements.txt

# Copy backend code
COPY backend/ ./backend/
COPY data/ ./data/

# Copy built frontend static files
COPY --from=frontend-builder /app/frontend/dist ./frontend/dist

ENV PYTHONPATH=/app
ENV APP_HOST=0.0.0.0
ENV APP_PORT=8000

EXPOSE 8000

# Start command: the backend starts the local MCP server in stdio mode.
CMD ["sh", "-c", "uvicorn backend.src.api.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
