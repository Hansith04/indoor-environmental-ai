# Indoor Environmental AI

Agentic RAG-based indoor environmental monitoring and
decision support under limited sensor availability.

HND Data Science research prototype for a Sri Lankan
university lecture hall.

The goal is to evaluate reliable, evidence-grounded
decisions with a reduced sensor set, not to replace
missing pollutant measurements with invented values.

## Proposed technology stack

- Next.js, React, TypeScript
- Python, FastAPI
- LangChain, LangGraph
- Retrieval-Augmented Generation
- ChromaDB
- SQLite
- ESP32 telemetry
- GitHub Codespaces

## Reference documentation

- AGENTS.md
- docs/PROJECT_RULES.md
- docs/RESEARCH_PLAN.md
- docs/ARCHITECTURE.md
- docs/LITERATURE_AND_PROTOCOL.md
- docs/SCIENCE_REVIEW.md
- docs/HANDOFF.md
- docs/CHANGELOG.md
- docs/NEXT_CHAT_PROMPT.md

## Current status

Phase 1 guideline retrieval and LangGraph CLI smoke-tested in Codespaces:
4 infrastructure tests passed, dependency check clean, expected guideline IDs retrieved.
Python 3.14.2 and key package versions recorded; local freeze generated.
See [Phase 1 setup](docs/PHASE1_SETUP.md). Remote lock commit, model generation,
hardware and research results remain pending. Revised scope requires supervisor approval.
