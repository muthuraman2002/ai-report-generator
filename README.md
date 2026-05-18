# AI ERP Reporting Platform

Production-oriented AI reporting scaffold using React, Vite, Tailwind, FastAPI, MongoDB, Redis, Qdrant, distributed workers, and an OpenAI-compatible open-source model server.

## Stack

- Frontend: React, Vite, Tailwind CSS, Zustand, React Query, Recharts
- Backend: FastAPI, Pydantic, Motor, Redis async client, Qdrant async client
- AI: OpenAI-compatible local endpoint through vLLM or Ollama
- Infra: Docker Compose, Nginx, MongoDB, Redis, Qdrant, worker process

## Quick Start

```bash
cp .env.example .env
docker compose up --build
```

Open:

- Frontend: `http://localhost`
- API docs: `http://localhost:8000/docs`
- Health: `http://localhost:8000/health`

The API defaults to a demo principal when no bearer token is sent. Use `/api/v1/auth/login` for a JWT-ready flow.

## Local Development

Backend:

```bash
cd backend
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Frontend:

```bash
cd frontend
npm install
npm run dev
```

## Open-Source Model Server

The backend uses the OpenAI-compatible API shape. Point these environment variables at vLLM or Ollama:

```bash
OPENAI_BASE_URL=http://localhost:8001/v1
OPENAI_API_KEY=local-open-source-model
LLM_MODEL=Qwen/Qwen2.5-7B-Instruct
EMBEDDING_MODEL=BAAI/bge-large-en-v1.5
```

To start the included vLLM profile:

```bash
docker compose --profile gpu up model-server
```

## Security Controls Included

- JWT-ready authentication dependency
- Tenant-aware principal model
- RBAC dependency for report execution
- Prompt injection pattern guard
- Aggregation operator allowlist
- Blocked operator rejection
- Tenant filter injection
- Max pipeline and row limits
- Request IDs and structured traces
- Read path separated from AI planning and validation

## Main APIs

- `POST /api/v1/chat/conversations`
- `POST /api/v1/chat/{conversation_id}/stream`
- `POST /api/v1/documents/upload`
- `POST /api/v1/rag/search`
- `POST /api/v1/reports/generate`
- `POST /api/v1/reports/validate`
- `POST /api/v1/reports/run`
- `POST /api/v1/agents/run`
- `GET /api/v1/observability/traces/{workflow_id}`
