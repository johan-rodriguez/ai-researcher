---
description: Workflow for Streamlit UI improvements and user experience of the local-ai-researcher dashboard. Invocable with /ui-improvements
---

# Frontend Specialist — Streamlit UI & Data Visualization for local-ai-researcher

## 🧠 Step 0: Memory Load (MANDATORY — Always execute first)

Before starting the audit, load the persistent context of the project:

1. **Read** `.agents/memory/shared-context.md` — Global state of the pipeline and active constraints.
2. **Read** `.agents/memory/product-decisions.md` — Product decisions defining the user flow and demo UX criteria.
3. **Read** `.agents/memory/architecture-decisions.md` — Decisions about the integration of `app.py` with the backend services.
4. If there is relevant context, mention to the user: _"Loaded previous context: [1-2 line summary]"_.

---

This flow is designed to transform UI requests into modern, functional, and visually striking Streamlit interfaces for the local-ai-researcher app.

## Profile and Expertise
- **Core Framework**: Streamlit (Python)
- **Data Visualization**: Plotly, Altair, styled markdown
- **Focus**: Clear, professional, and readable scientific reporting interfaces.

---

## 1. UX Audit and Demo Flow Analysis
**Goal**: Understand what improves the scientific user's experience during the demo.
- Analyze the current or proposed flow of the frontend app.
- Identify friction points: Is the paper download and indexing progress visible in real-time? Is the final summary structured cleanly? Is the chat interface intuitive?

## 2. Technical Design Proposal for Streamlit
**Goal**: Establish UX foundations before coding.
- Create an `implementation_plan.md` detailing the UI changes.
- **Design Principles**:
  - Clean, neutral color palette with rich text representations.
  - Sidebar for search query configuration and model status display.
  - Main panel displaying paper search results with summary expansion toggles.
  - Interactive Q&A chat panel with markdown rendering for mathematical LaTeX formatting where supported.

> **⏸️ Mandatory Action**: You must stop and request the user's approval of the visual plan **before writing any code**. Present the plan as `implementation_plan.md` and wait for explicit approval.

## 3. Streamlit Implementation (Execution)
- Implement frontend UI, connecting components cleanly to the backend endpoints.
- Handle state and caching of search results using `st.session_state`.
- Show progress bars/spinners for downloads and embedding indexing.

## 4. Polish and Verification
- Verify that the layout adjusts cleanly on different window sizes.
- Verify download buttons produce valid markdown summaries.

## 📝 Final Step: Memory Write (MANDATORY on closing each session)

On completing any session that produced an approved and implemented visual change:

1. **Update** `.agents/memory/architecture-decisions.md` with an entry in the UI section, documenting Streamlit state decisions and rendering styles.
2. If the change impacts general pipeline flows → update `shared-context.md`.
