# Memory: Architecture and Technical Decisions

> **Written by**: `/strict-development` and `/ui-improvements`
> **Read by**: All technical agents

---

## Usage Guide

This file records significant technical decisions made in local-ai-researcher.
The Software Architect must update it upon closing each approved `implementation_plan.md`.

---

## System Design Decisions

### Containerization Strategy: Fully Local Docker Compose

**Status**: `ACTIVE`

- The entire stack is orchestrated using `docker-compose.yml` to guarantee reproducibility across development machines.
- **Ollama Initialization**: A custom script `ollama/entrypoint.sh` runs inside the Ollama container. It waits for the Ollama server to boot and automatically runs `ollama pull llama3:8b` and `ollama pull nomic-embed-text` so the container is fully loaded on startup.
- **Shared Voluming**: A shared Docker volume `/data` allows the `backend` to write downloaded PDFs and the `vector-db` or loaders to access them directly.

---

### Retrieval Strategy: Dynamic Session Vector Collections

**Status**: `ACTIVE`

- When a paper is downloaded, it is parsed and chunked on-the-fly.
- To prevent vector databases from growing indefinitely or mixing unrelated topics, we use session-specific collections in the vector store (Chroma/Qdrant).
- Documents are embedded with `nomic-embed-text` and indexed into the session collection.
- Semantic search extracts relevant context only from papers selected by the user in the current session.

---

### LLM Strategy: Local-First Open Models

**Status**: `ACTIVE`

- Ollama runs locally at `http://ollama:11434` (internally within the docker network).
- Reasoning model: `llama3:8b` (or `mistral:7b`) with tool-calling capabilities.
- Embedding model: `nomic-embed-text`.
- The system must function 100% offline, without external API calls for LLM or Embeddings.

---

### Large Document Summarization: Map-Reduce Pipeline

**Status**: `ACTIVE`

- Papers are split into academic chunks using a `RecursiveCharacterTextSplitter` with `chunk_size` of 1000 tokens and `chunk_overlap` of 200 tokens.
- To summarize papers, a Map-Reduce architecture is used:
  - **Map step**: Each chunk is summarized individually or in batches by the local LLM.
  - **Reduce step**: Individual summaries are concatenated and consolidated into a unified Markdown report containing sections for Background, Methodology, Key Contributions, and Future Work.

---

## [2026-06-17] — Agent Harness Alignment

**Agent**: `/strict-development`
**Status**: `ACTIVE`
**Impact**: High

### Context
Aligning the agent environment and project memory with the new Autonomous AI Paper Researcher project requirements, replacing the previous SEC financial reporting structures.

### Decision
- Rewrote the `.agents/` folder workflows, memory, and progress files to match the local-ai-researcher requirements.
- Standardized the stack: Docker Compose, FastAPI, Streamlit, local Ollama models (`llama3:8b`, `nomic-embed-text`), and local vector database.
- Confirmed that LangSmith is integrated natively through environment variable initialization.

---

## [2026-06-17] — Phase 1a: Project Scaffold & Environment Configuration

**Agent**: `/strict-development`
**Status**: `ACTIVE`
**Impact**: Low

### Context
Initializing the base directory layout, python dependency configuration, and environmental blueprints for local-ai-researcher.

### Decision
- Formed the `backend/` and `frontend/` package skeletons with package initializers (`__init__.py`).
- Configured dependencies in `backend/requirements.txt` and `frontend/requirements.txt`.
- Documented environment properties in `.env.example`.
- Set up a workspace virtual environment `.venv` and verified clean import health.

---

## [2026-06-17] — Phase 1b: Docker Compose Infrastructure & Ollama Auto-Pull

**Agent**: `/strict-development`
**Status**: `ACTIVE`
**Impact**: Medium

### Context
Standardizing multi-container orchestration for local services including LLM engine (Ollama), storage (vector-db), and applications (FastAPI/Streamlit).

### Decision
- Defined a 4-service topology in `docker-compose.yml` communicating over a custom bridge network.
- Configured `ollama/entrypoint.sh` to boot the server in the background and pull `llama3:8b` and `nomic-embed-text` automatically.
- Created `Dockerfile` specifications for `backend` and `frontend` using Python 3.11-slim.

---

## [2026-06-17] — Phase 2a: ArXiv Search Tool

**Agent**: `/strict-development`
**Status**: `ACTIVE`
**Impact**: Low

### Context
Developing the initial integration with academic databases to support paper harvesting for the RAG search pipeline.

### Decision
- Built the `arxiv_search` LangChain tool wrapping the official `arxiv` Python SDK.
- Implemented a 3-second sleep throttle to guarantee respect for ArXiv's request limits.
- Configured result sets to sort by submission date, presenting the newest records first.
- Developed mocked unit testing in `backend/tests/test_tools.py` verifying API errors and zero-results outcomes.

---

## [2026-06-17] — Phase 2b: PDF Downloader & Academic Chunking Parser

**Agent**: `/strict-development`
**Status**: `ACTIVE`
**Impact**: Medium

### Context
Building a robust ingestion pipeline that can download PDFs securely, parse academic text, and chunk it properly to fit local model context sizes.

### Decision
- Implemented the `pdf_downloader_and_parser` LangChain tool.
- Configured configurable paths via the `DATA_DIR` environment variable to save files under `<DATA_DIR>/papers/`.
- Employed `PyPDFLoader` to parse PDF files.
- Used `RecursiveCharacterTextSplitter` with chunk size 1000 and overlap 200, defining separators in order of decreasing hierarchy (`\n\n`, `\n`, `.`, ` `).
- Designed structured exception catching returning empty results for corrupted, empty, or access-blocked PDFs.

---

## [2026-06-17] — Phase 3a: LangChain Tool-Calling Agent

**Agent**: `/strict-development`
**Status**: `ACTIVE`
**Impact**: Medium

### Context
Constructing the core agent loop using LangChain to allow autonomous decision-making around academic research tasks.

### Decision
- Formed the agent executor factory `get_agent()`.
- Standardized imports of `AgentExecutor` and `create_tool_calling_agent` to `langchain_classic.agents` to align with the active virtual environment package layout.
- Loaded local LLM configurations via `ChatOllama` matching environment variables.
- Bound the ArXiv search and PDF downloader/parser tools, backed by mock-based tests in `backend/tests/test_agent.py`.

---

## [2026-06-17] — Phase 3b: Map-Reduce Paper Summarization Chain

**Agent**: `/strict-development`
**Status**: `ACTIVE`
**Impact**: Medium

### Context
Summarizing large scientific documents within the narrow context limitations of local model footprints requires a Map-Reduce pipeline.

### Decision
- Implemented `summarize_paper` using LangChain PromptTemplates, LLMs, and output parsers.
- Developed the Map step, utilizing parallel execution via LangChain's Runnable batch processing framework to map summarized concepts from individual document chunks.
- Developed the Reduce step, consolidating mapped outputs into a structured Markdown document with exact headers for Background, Methodology, Key Contributions, and Future Work.
- Added test coverage in `backend/tests/test_agent.py` utilizing AIMessage mock responses.

---

## [2026-06-17] — Phase 4a: Dynamic Vector DB Indexing

**Agent**: `/strict-development`
**Status**: `ACTIVE`
**Impact**: Medium

### Context
Documents must be embedded and stored in session-specific vector collections dynamically to enable grounded, offline QA without mixing context between unrelated research topics.

### Decision
- Implemented a unified vector store factory in `backend/vector_store.py` supporting both Chroma and Qdrant.
- Imported `Qdrant` from the standalone `langchain_qdrant` package to support newer LangChain package distributions. Added the dependency to `backend/requirements.txt`.
- Generated deterministic chunk IDs (`f"{collection_name}_chunk_{i}"`) inside `index_paper` to guarantee idempotent inserts (preventing duplicate chunk indexing on repeated runs).
- Authored mock tests in `backend/tests/test_vector_store.py` verifying factory routing and indexing behavior.

---

## [2026-06-17] — Phase 4b: FastAPI Backend Endpoints

**Agent**: `/strict-development`
**Status**: `ACTIVE`
**Impact**: High

### Context
An API gateway layer is required to bridge the backend orchestration logic (searching, downloading, indexing, summarizing, and streaming chat responses) to external frontend consumers.

### Decision
- Developed the FastAPI application routing suite inside `backend/main.py`.
- Formulated search (`POST /search`), health-check (`GET /health`), and document summarization (`POST /summarize`) handlers.
- Created `POST /chat` enabling conversational grounding. The endpoint first performs similarity search over indexed chunks, and then yields streamed responses using FastAPI `StreamingResponse` wrapping `ChatOllama`'s async token generator (`astream`).
- Built verification tests in `backend/tests/test_main.py` utilizing the FastAPI `TestClient` and mock overrides.

---

## [2026-06-17] — Phase 5a: Streamlit Search & Summary UI

**Agent**: `/strict-development`
**Status**: `ACTIVE`
**Impact**: High

### Context
Users require an intuitive, premium dashboard interface to search academic repositories and compile multi-page PDF documents.

### Decision
- Initialized the Streamlit dashboard structure inside `frontend/app.py`.
- Injected custom, glassmorphic CSS stylings featuring Harmonized colors and the Outfit Google Font to improve visual aesthetic.
- Developed real-time sidebar connection monitors verifying FastAPI backend availability.
- Created expandable result cards presenting ArXiv search outcomes with collapsible abstracts and action buttons triggering `POST /summarize` background compiles.

---

## [2026-06-17] — Phase 5b: Streamlit Interactive Chat & LangSmith Config Panel

**Agent**: `/strict-development`
**Status**: `ACTIVE`
**Impact**: Medium

### Context
To enable grounded QA on summarized papers and support runtime observability, the frontend needs to expose configuration override switches and a streaming conversation module.

### Decision
- Augmented `frontend/app.py` with an interactive, grounded chat window grouped inside tab containers alongside compiled document reports.
- Connected the conversation input to the streaming endpoint (`POST /chat`), capturing the HTTP event stream token-by-token using `iter_content` and writing via Streamlit's `st.write_stream` wrapper.
- Implemented chat session clearing logic resetting conversation history when starting a new paper compilation.
- Integrated a sidebar configuration panel caching `LANGCHAIN_API_KEY` and `LANGCHAIN_PROJECT` inside `st.session_state` and injecting them inside request headers.

---

## [2026-06-17] — Fix ArXiv Search and LangSmith Tracing Configuration

**Agent**: `/strict-development`
**Status**: `ACTIVE`
**Impact**: Medium

### Context
- The ArXiv search tool was returning the same newest papers globally rather than matching the query relevance.
- The LangChain/LangSmith environment configurations (API key, project) from `.env` were not being loaded, not displayed in the Streamlit UI, and tracing information was not sent to LangSmith.

### Decision
- Changed ArXiv SortCriterion to `Relevance` to match search query intent, and implemented client-side sorting by publication date descending in `backend/tools.py` to preserve the chronological presentation constraint.
- Added `dotenv` loading to both `backend/main.py` and `frontend/app.py` to securely read configuration.
- Exposed the `.env` variables to the Streamlit `frontend` container by specifying the `env_file` property under `frontend` in `docker-compose.yml`.
- Configured frontend session state to initialize default tracing values from the environment variables, displaying them in the sidebar config panel.
- Implemented request-scoped middleware in `backend/main.py` to capture tracing headers (`x-langchain-*`) and temporarily configure LangChain environment settings during API request evaluation.
- Augmented the frontend `/summarize` post-request to propagate tracing headers.

### Rationale
- Local sorting by publication date preserves the requirement to present the newest records first while using `Relevance` sorting in the query ensures we return papers related to the search query.
- Middleware prevents multi-tenant or concurrent trace header leakage in the FastAPI backend service.

### Impact on Other Domains
- **Frontend**: API keys from `.env` now populate in the sidebar, and tracing runs automatically when tracing headers are sent.
- **Product**: Higher user satisfaction as search results actually match queries.
- **Infra/Performance**: `docker-compose.yml` mounts the environment variables into the frontend context.










