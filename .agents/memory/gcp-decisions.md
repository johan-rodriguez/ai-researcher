# Memory: Local Infrastructure and Performance Decisions

> **Written by**: `/llm-infra-expert`
> **Read by**: `/strict-development`, `/product-manager`

---

## Usage Guide

This file records resource requirements, hardware optimizations, and local performance benchmarks for running Ollama and Qdrant/Chroma locally.
Update upon completing performance audits or recommending infrastructure changes.

---

## Hardware Configuration Recommendations

### 1. Apple Silicon Mac (M1/M2/M3) - Recommended
| Component | Minimum | Recommended |
|---|---|---|
| RAM | 16 GB Unified Memory | 32+ GB Unified Memory |
| Engine | Native Metal Acceleration | Native Metal Acceleration |
| Model Performance | ~15 tokens/sec (llama3:8b) | ~25 tokens/sec (llama3:8b) |

### 2. Linux / Windows (NVIDIA CUDA)
| Component | Minimum | Recommended |
|---|---|---|
| GPU | RTX 3060 (12GB VRAM) | RTX 4070/4080 (12+ GB VRAM) |
| System RAM | 16 GB RAM | 32 GB RAM |
| Engine | CUDA 12.x | CUDA 12.x |

---

## Performance and Resource Benchmarks

- **Ollama memory foot-print**: ~4.8 GB RAM when running `llama3:8b` and `nomic-embed-text` concurrently.
- **Embedding latency**: ~20ms per sentence with `nomic-embed-text` locally.
- **RAG QA Latency**: ~3 to 8 seconds total response time using local `llama3:8b` (depending on retrieval size `k`).
- **Map-Reduce latency**: For a standard 10-page paper (~6,000 tokens split into 6 chunks):
  - Map step: ~15 seconds (summarizing 6 chunks in parallel batches).
  - Reduce step: ~5 seconds (generating the consolidated summary).
  - Total latency: ~20 seconds.

---

## Infrastructure Decisions

### [2026-06-17] — Multi-Container Network Integration

**Agent**: `/llm-infra-expert`
**Status**: `ACTIVE`
**Impact**: High

- **Decision**: Backend FastAPI connects to Ollama via HTTP request to `http://ollama:11434` inside the Docker user-defined bridge network.
- **Decision**: Vector database (Chroma/Qdrant) runs in a standalone container to ensure backend crashes do not corrupt vector storage or memory.
- **Rationale**: Isolating services ensures that the high RAM usage of the Ollama service does not cause Out-Of-Memory (OOM) kills on the FastAPI or Streamlit services.
