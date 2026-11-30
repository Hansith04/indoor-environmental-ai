# Living Project Handoff

Date: 2026-11-30 (Asia/Colombo)

Current phase: Phase 1 — Scientific Foundation and AI Environment Setup (initial code authored; runtime verification pending)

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

## Phase 1 session checkpoint (2026-11-30)

- Remote main audited at 2e1e9dbb2a227c281de6ea51d9db9c6438feb313; README, AGENTS and all eight existing docs read. No previous implementation in remote tree.
- Targeted literature and SL 2022 Table 2 / WHO 2021 values checked; related work rules out a first-ever Agentic RAG claim. Scope and novelty remain provisional.
- Authored backend/requirements.txt, backend/app/retrieval/seed.py, backend/app/ai/phase1.py, backend/tests/test_phase1.py, knowledge_base/seed_guidelines.json and docs/PHASE1_SETUP.md.
- Default smoke path uses token hashing, in-memory Chroma and conditional LangGraph routing, without LLM generation. Optional paid path requires explicit provider/model credentials and approval; no API usage incurred.
- Runtime verification not performed: current execution environment lacks LangGraph, LangChain and Chroma; Codespaces installation/test output pending. Four tests authored, none executed. No measurements, experiments, model performance or full agent implementation verified.
- Remaining blockers: supervisor approval; public dataset and license; real sensor checks and safe PMS connector; noise scope; model provider/budget; prior ML and MLflow audit. Deadline remains Dec 1 23:59.
- Commit identifier: use git log -1 for this checkpoint's actual commit SHA (a commit cannot contain its own hash).

## Exact next step (supersedes original Phase 1 sequence)

Open Codespaces at the research repo, inspect git status, then follow docs/PHASE1_SETUP.md if clean.
Run dependency install, pip check, all four tests, and guideline CLI smoke. Send exact output
and resolved versions; commit the lock only after verified install. Fix failures before moving on.
Then implement bounded read-only telemetry tools and agent evidence checks, choose an accessible
model within approved budget, and evaluate matched baselines. No optional frontend/forecasting
work ahead of this gate.

## Original Phase 1 sequence (historical)

1. Synchronize Codespaces with remote main (check git status, then git pull --ff-only origin main if clean).
2. Read README.md, AGENTS.md and all reference documents in docs/.
3. Verify the highest-priority scientific literature and refine the provisional gap and pilot protocol.
4. Audit any available existing implementation; select a minimal AI environment and providers subject to cost and access.
5. Start a minimal RAG prototype only after documenting justification and acceptance criteria.

Prioritize a reproducible, evaluated AI prototype; avoid unnecessary cloud accounts and frontend work. No experimental claims without evidence.

## Continuation

Follow docs/NEXT_CHAT_PROMPT.md and docs/PROJECT_RULES.md. Update this handoff after every project response, document decisions and verified results, and report actual commits. Repository access confirmed; direct write success must be verified from returned commit results.
