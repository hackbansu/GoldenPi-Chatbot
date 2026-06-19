# GoldenPi FAQ RAG

A conversational RAG system for GoldenPi FAQs, built with Python, LangChain, FastAPI, and React. It answers general bond and platform questions from a vectorized FAQ knowledge base and can query live bond data via the GoldenPi MCP server.

## Features

- **FAQ RAG**: Retrieves answers from GoldenPi FAQ JSON files and surfaces FAQ page links when relevant.
- **Live bond data**: Connects to the GoldenPi MCP server over SSE to list, search, and get bond details.
- **Multi-turn memory**: Server-side session memory with 1-hour TTL and anaphora resolution (e.g., "tell me more about the first one").
- **Streaming UI**: React frontend streams tokens and progress indicators from FastAPI.
- **Extensible vector store**: ChromaDB by default; abstraction allows swapping to Pinecone/Qdrant later.

## Architecture

```
React Frontend  --SSE-->  FastAPI Backend
                               |
                +--------------+-------------+
                |                            |
          FAQ RAG Chain              LangGraph Agent
          (ChromaDB)                 (FAQ retriever +
                |                     MCP bond tools)
                |                            |
         OpenAI Embeddings           GoldenPi MCP Server
         + LLM                        (remote SSE)
```

## Tech stack

- **Backend**: FastAPI, LangChain, LangGraph, OpenAI, ChromaDB
- **Frontend**: React, Vite, TypeScript
- **MCP**: Official `mcp` Python SDK, SSE transport
- **Deployment**: Render.com (single Web Service)

## Local development

### 1. Clone and prepare

```bash
cd goldenpi-faq-rag
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY
```

### 2. Create a Python virtual environment

```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

### 3. Install backend dependencies

```bash
pip install -r backend/requirements.txt
pip install -e ./goldenpi-mcp
```

### 4. Build the FAQ vector index

```bash
python -m backend.scripts.build_index
```

This reads `data/raw/*.json`, embeds the Q&A pairs with OpenAI, and stores them in `data/processed/chroma/`.

The generated index is committed to the repository, so you only need to rerun this command when the FAQ data changes.

### 5. Start the MCP server locally (optional but recommended)

The remote MCP server (`https://goldenpi-mcp.onrender.com/sse`) can be slow to cold-start. For faster local development, run the MCP server included in this repo:

```bash
python -m goldenpi_mcp.server --transport sse --host 127.0.0.1 --port 8080
```

Then set the backend to connect to it:

```bash
export MCP_SERVER_URL=http://127.0.0.1:8080/sse
```

### 6. Start the backend

```bash
uvicorn backend.src.api.main:app --reload --host 0.0.0.0 --port 8000
```

The backend connects to the MCP server and loads the bond tools **during startup**. If the MCP server is unreachable, the application exits immediately.

Test the health endpoint:

```bash
curl http://localhost:8000/health
```

### 7. Start the frontend

In a new terminal:

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173 in your browser.

If you built the production frontend (`npm run build`), the backend will serve it at http://localhost:8000/ automatically.

### 7. Test the API directly

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "test-session-1",
    "message": "What are tax-free bonds?"
  }'
```

## Project structure

```
goldenpi-faq-rag/
├── backend/
│   ├── src/
│   │   ├── api/              # FastAPI app and models
│   │   ├── agents/           # Router, rewriter, memory, bond agent, FAQ tool
│   │   ├── config.py         # Pydantic settings
│   │   ├── embeddings/       # Embedding model factory
│   │   ├── ingestion/        # FAQ JSON loader
│   │   ├── mcp/              # MCP SSE adapter and tool wrappers
│   │   ├── retrieval/        # RAG chain and prompts
│   │   └── vectorstore/      # ChromaDB + abstraction
│   ├── scripts/
│   │   └── build_index.py    # Index builder
│   └── requirements.txt
├── frontend/
│   └── src/
│       ├── components/       # Chat, Message, CitationList
│       ├── api.ts            # SSE client
│       └── App.tsx
├── data/
│   ├── raw/                  # FAQ JSON files
│   └── processed/            # ChromaDB index
├── goldenpi-mcp/             # Existing MCP server (used remotely)
├── Dockerfile
├── render.yaml
└── .env.example
```

## Environment variables

| Variable | Description | Default |
|----------|-------------|---------|
| `OPENAI_API_KEY` | OpenAI API key | required |
| `OPENAI_MODEL` | Chat model | `gpt-4o-mini` |
| `OPENAI_EMBEDDING_MODEL` | Embedding model | `text-embedding-3-small` |
| `MCP_SERVER_URL` | GoldenPi MCP server SSE URL | `https://goldenpi-mcp.onrender.com/sse` |
| `RETRIEVER_K` | Number of FAQ chunks to retrieve | `5` |
| `SESSION_TTL_SECONDS` | Session memory TTL | `3600` |
| `SESSION_MAX_HISTORY` | Max conversation turns kept in memory | `5` |
| `CORS_ORIGINS` | Comma-separated allowed origins | `http://localhost:5173,http://localhost:3000` |
| `LOG_LEVEL` | Logging level | `INFO` |

## Deployment on Render

### Option A: Deploy via `render.yaml` (recommended)

1. Push this repository to GitHub.
2. In Render, click **New +** → **Blueprint**.
3. Connect your GitHub repo and select `render.yaml`.
4. Add the environment variable `OPENAI_API_KEY` in the Render dashboard.
5. Deploy.

Render will install dependencies and start the FastAPI server. The ChromaDB vector index is already committed in the repository.

### Option B: Manual Web Service

1. Create a new **Web Service** in Render.
2. Connect your GitHub repo.
3. Set:
   - **Runtime**: Python 3
   - **Build command**: `pip install -r backend/requirements.txt`
   - **Start command**: `uvicorn backend.src.api.main:app --host 0.0.0.0 --port $PORT`
4. Add environment variables from `.env.example`.
5. Deploy.

### Option C: Docker

1. Build the image locally or on Render:

```bash
docker build -t goldenpi-faq-rag .
```

2. Run:

```bash
docker run -p 8000:8000 -e OPENAI_API_KEY=$OPENAI_API_KEY goldenpi-faq-rag
```

## Streaming events

The `/chat` endpoint returns server-sent events (SSE):

| Event | Description |
|-------|-------------|
| `rewriting` | Query is being rewritten using conversation history |
| `tool_call` | Agent is calling a bond tool |
| `tool_result` | Tool call completed |
| `token` | LLM answer token |
| `done` | End of stream |

## Extending the vector store

To switch from ChromaDB to a remote vector DB:

1. Implement the `VectorStore` protocol in `backend/src/vectorstore/`.
2. Update `backend/src/vectorstore/factory.py` to return your implementation based on `VECTOR_STORE_PROVIDER`.
3. No changes needed in the RAG chain or agent.

## Logging and debugging

The backend uses Python’s standard `logging` module. Set the `LOG_LEVEL` environment variable to control verbosity.

### Enable debug logging

```bash
LOG_LEVEL=DEBUG uvicorn backend.src.api.main:app --reload
```

At `DEBUG` level you will see:

- Original vs rewritten queries.
- FAQ documents retrieved for each query.
- Each `think` reasoning step.
- Every MCP tool call with full arguments.
- Raw MCP tool results (truncated preview).
- Anaphora resolution steps.

### Example

```bash
LOG_LEVEL=DEBUG uvicorn backend.src.api.main:app --host 0.0.0.0 --port 8000
```

This is the fastest way to debug why the agent chose a particular tool or what data it received.

## Troubleshooting

### `ModuleNotFoundError: No module named 'backend'`

Set `PYTHONPATH` to the project root:

```bash
export PYTHONPATH=$(pwd)
```

### Vector index is missing

Run:

```bash
python -m backend.scripts.build_index
```

### MCP server connection fails

- Verify `MCP_SERVER_URL` is correct.
- Ensure the remote MCP server is running and accessible (free Render tier may take 30–60s to cold-start).
- For local development, run the MCP server from this repo (see step 5 above) and point `MCP_SERVER_URL` to `http://127.0.0.1:8080/sse`.
- Check backend logs for SSE connection errors.

### Render build fails with OpenAI error

Make sure `OPENAI_API_KEY` is set in the Render dashboard **before** deploying. The index is built during the Render build step.

## License

MIT
