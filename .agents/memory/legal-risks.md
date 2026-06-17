# Memory: Legal Risks and Compliance

> **Written by**: `/legal-advisor`
> **Read by**: `/product-manager`, `/strict-development`

---

## Usage Guide

This file records identified legal risks regarding academic paper processing, copyrights, scraping guidelines, and local data usage.
The Legal Advisor must update it at the end of each consultation that produces a relevant finding.

---

## Active Risks

| ID | Risk | Severity | Proposed Mitigation | Status |
|---|---|---|---|---|
| LEG-01 | **Academic Copyright and Redistribution**: Downloading full PDF papers from ArXiv and storing them. | Low | Papers are retrieved via the official ArXiv API which permits fair use for research. The system will store PDFs locally inside the container for the user's personal session only and will not redistribute them. | `MITIGATED` |
| LEG-02 | **GitHub Code Licensing**: Scraping code repositories linked in papers. Code might have restrictive licenses (e.g., GPL, proprietary). | Medium | The GitHub scraper must only extract the `README.md` and basic file structures for high-level context, and must not parse or copy actual source code files without notifying the user of the repository's license. | `UNDER_REVIEW` |
| LEG-03 | **Accuracy of Generated Summaries**: LLMs hallucinating mathematical equations or empirical results from papers. | High | Always provide direct citations/links to the source paper PDF. Prompt the agent to decline to answer if the information is not supported by the vector database retrieval chunks. | `UNDER_MITIGATION` |

---

## Findings and Consultations

### [2026-06-17] — Legal Guidelines for Scientific Paper Scraping

**Agent**: `/legal-advisor`
**Status**: `ACTIVE`
**Impact**: Medium

- **Finding**: ArXiv's Terms of Use allow automated retrieval via their API as long as rate limits are respected (maximum 1 request per 3 seconds is recommended).
- **Mitigation**: Implement a rate-limiter or sleep mechanism in `backend/tools.py` for all ArXiv search and download calls.
- **Visual Aid**: Display a disclaimer in the Streamlit UI stating that generated summaries are AI-generated approximations and users should refer to the original publication for peer-reviewed details.
