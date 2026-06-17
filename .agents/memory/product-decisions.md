# Memory: Product Decisions

> **Written by**: `/product-manager`
> **Read by**: `/strict-development`, `/ui-improvements`, `/llm-infra-expert`

---

## Usage Guide

This file records approved product decisions, the prioritized roadmap by phases, and active experiments.
The PM must update it at the end of any session that produces a decision or priority change.

---

## Product Roadmap (Prioritized Phases)

| Priority | Phase | Description | Status |
|-----------|------|-------------|--------|
| 1 (MUST)  | Phase 1 | Infrastructure: Build containerized stack with Ollama automatic model setup | Pending |
| 2 (MUST)  | Phase 2 | Tooling: Connect to ArXiv search & PDF parsing with academic character splitter | Pending |
| 3 (MUST)  | Phase 3 | Core Agent: Tool calling logic & Map-Reduce summaries for large papers | Pending |
| 4 (MUST)  | Phase 4 | Backend/Vector DB: FastAPI routes & dynamic hot indexing of PDFs | Pending |
| 5 (MUST)  | Phase 5 | Frontend: Streamlit UI for search, summary generation, and papers Q&A | Pending |
| 6 (SHOULD)| Post-MVP | GitHub repository parsing to fetch READMEs for code-based papers | Backlog |
| 7 (COULD) | Post-MVP | Export consolidated literature review to PDF/Docx format | Backlog |

---

## Key Value Proposition

- **Privacy & Security**: 100% offline scientific paper exploration without sending data to external APIs.
- **Accurate Grounding**: Uses dynamic RAG indexing to prevent hallucinations.
- **Concise Summaries**: Map-Reduce architecture ensures full papers are summarized accurately within small context limits.
- **Reproducible**: One command setup (`docker-compose up --build`).

---

## Decisions Made

### [2026-06-17] — Definition of local-ai-researcher Scope

**Agent**: `/product-manager`
**Status**: `ACTIVE`
**Impact**: High

- **Scope**: The MVP must implement exactly the 5 phases defined in `local-ai-researcher-requirements.md`.
- **Target Experience**: A user types a search term (e.g. "transformer models"), gets a list of relevant ArXiv papers, clicks a button to download and summarize, and then has an interactive chatbot where they can ask technical questions grounded on that specific paper's content.

---

### [2026-06-17] — Granular Stage Breakdown: 5 Phases → 10 Actionable Stages

**Agent**: `/product-manager`
**Status**: `ACTIVE`
**Impact**: High

#### Context
The 5 MVP phases were too coarse for a coding agent to execute without ambiguity. Each phase contained multiple independent concerns with different test strategies and file ownership.

#### Decision
Broke the 5 phases into 10 granular, independently testable stages in `feature_list.json`:

| Stage ID | Name | Phase |
|---|---|---|
| `phase_1a_project_scaffold` | Project Scaffold & Environment Configuration | 1 |
| `phase_1b_docker_infrastructure` | Docker Compose Infrastructure & Ollama Auto-Pull | 1 |
| `phase_2a_arxiv_search_tool` | ArXiv Search Tool | 2 |
| `phase_2b_pdf_downloader_parser` | PDF Downloader & Academic Chunking Parser | 2 |
| `phase_3a_agent_core` | LangChain Tool-Calling Agent | 3 |
| `phase_3b_map_reduce_summarizer` | Map-Reduce Paper Summarization Chain | 3 |
| `phase_4a_vector_db_indexing` | Dynamic Vector DB Indexing | 4 |
| `phase_4b_fastapi_endpoints` | FastAPI Backend Endpoints | 4 |
| `phase_5a_streamlit_search_and_summary` | Streamlit Search & Summary UI | 5 |
| `phase_5b_streamlit_chat_and_langsmith_config` | Streamlit Interactive Chat & LangSmith Config Panel | 5 |

#### Rationale
- Each stage produces exactly one or two verifiable files + one test file.
- Dependencies are strictly sequential within each phase (a → b order).
- All external API calls are mocked in tests so no internet or running Ollama is needed to validate.
- Phase 5 is split to separate core display logic from interactive chat streaming, reducing debugging complexity.

