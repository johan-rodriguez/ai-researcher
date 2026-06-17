# Shared Context — local-ai-researcher (Cross-Domain)

> **File read by ALL agents when starting a session.**
> Only contains critical cross-domain information. Update with moderation.

---

## General Project State

- **Name**: Autonomous AI Paper Researcher (local-ai-researcher)
- **Current Version**: Active development (MVP)
- **Purpose**: A containerized, local-first scientific research assistant. It fetches papers from ArXiv, extracts code references, embeds/indexes them dynamically, and provides high-quality Map-Reduce summaries and Q&A using local models.
- **Stack**:
  - **Core Orchestration**: LangChain (with Tool Calling / ReACT agent)
  - **Backend API**: FastAPI
  - **Vector DB**: Qdrant / Chroma (persisted in a local volume)
  - **LLM Engine**: Ollama (Local models: `llama3:8b` or `mistral:7b` for reasoning, `nomic-embed-text` for embedding)
  - **Observability**: LangSmith (for prompt monitoring, agent tracing, and Map-Reduce evaluation)
  - **UI / Frontend**: Streamlit (displaying search, progress, reports, and interactive chat)
- **Target Users**: AI researchers, engineers, and students looking for offline scientific discovery.

## Active Repository Structure

```
ai-researcher/
├── docker-compose.yml  → Container orchestration for all services
├── backend/
│   ├── Dockerfile
│   ├── main.py        → FastAPI endpoints
│   ├── tools.py       → ArXiv Search, PDF Downloader, GitHub Scraper tools
│   ├── agent.py       → LangChain agent definition and Map-Reduce logic
│   └── requirements.txt
├── frontend/
│   ├── Dockerfile
│   ├── app.py         → Streamlit UI
│   └── requirements.txt
└── ollama/
    └── entrypoint.sh  → Auto-pulls llama3:8b and nomic-embed-text
```

## Agent Tools

| Tool | Input | Output | Status |
|------|-------|--------|--------|
| `arxiv_search` | Search query | Metadatas (Title, Authors, Summary, PDF URL) | Pending |
| `pdf_downloader` | PDF URL | File path (stored in shared volume) | Pending |
| `pdf_parser` | File path | Document chunks (~1000 tokens, 200 overlap) | Pending |
| `github_scraper` | Repo URL | README.md content | Pending |

## Active Cross-Domain Constraints

- **100% Local Processing**: All LLM inference and embeddings must run inside the local `ollama` container to guarantee privacy and network-independence.
- **Map-Reduce for Summaries**: Full papers exceed typical 7B/8B local model context windows. Map-Reduce chain must be used to generate initial summaries in parallel chunks.
- **Dynamic RAG**: Every newly downloaded paper must be dynamically indexed into a session-specific vector store collection to support accurate Q&A without cross-talk.
- **LangSmith Tracing**: Tracing must initialize automatically using environment variables for developer observability.

## Development Phases (Roadmap)

| Phase | Name | Status |
|------|--------|--------|
| Phase 1 | Infrastructure Base (Docker Compose + Ollama auto-pull) | Pending |
| Phase 2 | Connectors and Tools (ArXiv, PDF Parsing) | Pending |
| Phase 3 | Core Agent & Map-Reduce Logic | Pending |
| Phase 4 | FastAPI & Vector DB Integration | Pending |
| Phase 5 | Streamlit Frontend & Polish | Pending |
