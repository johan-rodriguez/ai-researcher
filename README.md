# 🔬 Autonomous AI Paper Researcher (local-ai-researcher)

A containerized, local-first scientific research assistant. It fetches academic publications from **ArXiv**, downloads and chunks PDFs using custom academic text splitting, dynamically indexes them into a local Vector DB, and provides high-quality **Map-Reduce summarization** and grounded conversational **Q&A** using local models running on **Ollama**.

Observability and agent tracing are integrated out-of-the-box via **LangSmith**.

---

## 🚀 Key Features

- **100% Offline Processing**: All LLM reasoning and embeddings run inside a local Ollama container to guarantee complete data privacy.
- **Academic Ingestion Pipeline**: Auto-throttling ArXiv search connector combined with a `RecursiveCharacterTextSplitter` configured for dual-column papers (~1000 chunk size, ~200 overlap).
- **Dynamic RAG Indexing**: Automatically builds isolated session collections in Chroma/Qdrant database on paper ingestion to enable grounded Q&A without document cross-talk.
- **Large Document Summarization**: Uses a Map-Reduce architecture to map individual segment insights and reduce them into a consolidated Markdown report (Background, Methodology, Key Contributions, Future Work).
- **Streamlit Frontend**: A responsive dashboard featuring expandable result cards, real-time backend health monitors, Markdown summaries, a streaming grounded chatbot, and a Chroma Vector DB explorer.
- **Observability Panel**: Built-in LangSmith configuration panel to dynamically set tracing credentials and monitor agent execution in real-time.

---

## 🛠️ Architecture Stack

- **Core Orchestration**: [LangChain](https://github.com/langchain-ai/langchain)
- **Backend API**: [FastAPI](https://fastapi.tiangolo.com/) (Python 3.11-slim)
- **Frontend Dashboard**: [Streamlit](https://streamlit.io/)
- **LLM Reasoning & Embeddings**: [Ollama](https://ollama.com/) (Running `llama3:8b` and `nomic-embed-text`)
- **Vector Storage**: [Chroma DB](https://www.trychroma.com/) / [Qdrant](https://qdrant.tech/)
- **Tracing**: [LangSmith](https://www.langchain.com/langsmith)

---

## ⚙️ Configuration (`.env`)

Create a `.env` file in the root of your directory (copying from `.env.example`). The key variables are:

```env
# Ollama Configuration
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3:8b
OLLAMA_EMBEDDING_MODEL=nomic-embed-text

# Vector Database (chroma or qdrant)
VECTOR_DB_BACKEND=chroma
VECTOR_DB_HOST=localhost

# LangSmith Configuration (Optional but highly recommended)
LANGCHAIN_TRACING_V2=false
LANGCHAIN_ENDPOINT=https://api.smith.langchain.com
LANGCHAIN_API_KEY=your_langsmith_api_key
LANGCHAIN_PROJECT=local-ai-researcher

# General Directories
DATA_DIR=/data
```

---

## 📦 Run with Docker Compose

Ensure you have Docker and Docker Compose installed. Execute the following single command to start the entire environment:

```bash
docker-compose up --build
```

### Services Orchestrated:
1. **Ollama Container**: Automatically pulls and loads `llama3:8b` and `nomic-embed-text` embedding models on first startup.
2. **Vector DB Container**: Runs a persistent Chroma DB instance.
3. **Backend Container (FastAPI)**: Serves endpoints at `http://localhost:8000`.
4. **Frontend Container (Streamlit)**: Serves dashboard at `http://localhost:8501`.

---

## 🧪 Development & Running Tests

To run the backend tests locally, set up a virtual environment and run the test suite:

```bash
# Set up virtual environment
python -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt -r frontend/requirements.txt

# Run Unit Tests (Mocking all network/model endpoints)
PYTHONPATH=. pytest backend/tests
```

---

## 🗂️ Project Directory Structure

```
ai-researcher/
├── docker-compose.yml     # Multi-service composition
├── .env                  # Local configurations
├── backend/
│   ├── main.py           # FastAPI server & LangSmith tracing middleware
│   ├── tools.py          # ArXiv Search & PDF downloader/parser tools
│   ├── agent.py          # LLM integrations & Map-Reduce summary logic
│   ├── vector_store.py   # Chroma/Qdrant RAG index controllers
│   ├── requirements.txt
│   └── tests/            # Mocked test suites
├── frontend/
│   ├── app.py            # Streamlit dashboard & Vector DB explorer
│   └── requirements.txt
└── ollama/
    └── entrypoint.sh     # Automatically boots server and pre-pulls models
```

---

## 🛡️ License

This project is open-source and licensed under the MIT License.
