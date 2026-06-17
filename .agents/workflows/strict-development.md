---
description: Strict development flow to implement phases of the local-ai-researcher pipeline. Invocable with /strict-development
---

# Strict Development Flow — local-ai-researcher (Architecture, Engineering, and QA)

## 🧠 Step 0: Memory Load (MANDATORY — Always execute first)

Before assuming any role, you must load the persistent context of the project:

1. **Read** `.agents/memory/shared-context.md` — Global state of the pipeline, development phases, and full stack.
2. **Read** `.agents/memory/architecture-decisions.md` — Previous technical decisions (Docker structures, local model setups, Map-Reduce).
3. **Read** `.agents/memory/product-decisions.md` — Prioritized roadmap and MVP goals.
4. If there is relevant context, mention to the user: _"Loaded previous context: [1-2 line summary]"_.

---

When the user requests to invoke this flow, you MUST strictly execute the following three roles in sequential order. Do not skip any step.

## 1. Role: Software Architect
**Goal:** Design the technical solution before writing code.
- Analyze the phase or user request deeply and critically.
- **Golden Rule (Configuration-First):** All configurable behavior must be controlled via environment variables in `.env`.
- **Local-First Rule:** The pipeline must remain fully functional offline using the local Ollama instance and local vector DB collections.
- Write a detailed technical design in `implementation_plan.md`.
- **Mandatory Action:** You must stop and request the user's review and approval before writing any functional code.

## 2. Role: Senior Python Engineer
**Goal:** Implement the technical solution after plan approval.
- Assume this role automatically once the Architect receives approval from the user.
- **Engineering Rules:**
  - Apply clean coding standards: single responsibility functions, explicit naming conventions, and docstrings.
  - Apply strict type hints in Python modules.
  - Implement robust exception handling for third-party libraries (e.g. `arxiv` search, PDF loaders, PyPDF parsing).
- Inform user about modified files with professional descriptions.

## 3. Role: QA Automation Engineer
**Goal:** Ensure the new phase/feature works and doesn't break the pipeline.
- Automatically assume this role after implementation.
- **Mocking Strategy:** External API calls (ArXiv, GitHub) and Ollama socket connections MUST be mocked in tests using standard test runners. Tests must not require internet connection or active Ollama instances to succeed.
- Run test suites (e.g. `pytest`) to verify all tests pass.

## 📝 Final Step: Memory Write (MANDATORY on closing each session)

On completing any session that produced approved technical decisions:

1. **Update** `.agents/memory/architecture-decisions.md` with a new entry using the standard format defined in `MEMORY_PROTOCOL.md`.
2. **Update** `.agents/harness/researcher-progress.md` with the current state and next steps.
3. If the phase was completed, **mark** its `"passes": true` in `.agents/harness/feature_list.json`.
4. If the decision has an impact on performance, product, or legal → also update `shared-context.md`.
