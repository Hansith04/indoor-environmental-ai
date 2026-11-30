# Living Project Handoff

Date: 2026-11-30 (Asia/Colombo)

Current phase: Phase 1 — Scientific Foundation and AI Environment Setup (not started)

## Verified progress

- Phase 0 completed: repository scaffold, research documents, and agent rules created.
- Initial commit `c2a3547` pushed to main, confirmed by user-provided Codespaces output; 30 staged changes passed Git whitespace validation.
- Repository: https://github.com/Hansith04/indoor-environmental-ai
- Repository remains private. GitHub integration now returns repository metadata with read and push permission, and successfully retrieved HANDOFF.md, CHANGELOG.md and AGENTS.md.
- No application implementation, hardware tests, sensor accuracy or AI experiments verified.

## Research direction and constraints

- Agentic RAG for evidence-grounded indoor environmental decision support under limited sensor availability; research gap and revised scope require literature verification and supervisor approval.
- Temperature, humidity and illuminance sensing feasible in principle; actual hardware functionality unverified.
- CO2, PM2.5 and PM10 unavailable. Never invent measurements or treat outdoor data, historical replay or estimates as live indoor observations.
- PMS7003 connector damaged; wiring must be checked before powering.
- Prior predictive ML work is inconsistent in the thesis and must be audited before any claims; confirm MLflow requirements with supervisor.
- Deadline: 2026-12-01 at 23:59 Sri Lankan time.

## Proposed architecture

Next.js/React/TypeScript, FastAPI/Python, LangChain, LangGraph, RAG, ChromaDB, SQLite and dynamic ESP32 telemetry via a local bridge or authenticated HTTP. These are design choices, not implemented components. LLM and embedding provider selection pending.

## Exact next step

1. Synchronize Codespaces with remote main (check git status, then git pull --ff-only origin main if clean).
2. Read README.md, AGENTS.md and all reference documents in docs/.
3. Verify the highest-priority scientific literature and refine the provisional gap and pilot protocol.
4. Audit any available existing implementation; select a minimal AI environment and providers subject to cost and access.
5. Start a minimal RAG prototype only after documenting justification and acceptance criteria.

Prioritize a reproducible, evaluated AI prototype; avoid unnecessary cloud accounts and frontend work. No experimental claims without evidence.

## Continuation

Follow docs/NEXT_CHAT_PROMPT.md and docs/PROJECT_RULES.md. Update this handoff after every project response, document decisions and verified results, and report actual commits. Repository access confirmed; direct write success must be verified from returned commit results.
