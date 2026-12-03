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

Phase 1 closed: 4 infrastructure tests passed in Codespaces and 109 pinned dependency entries verified remotely. Python 3.14.2 recorded; clean reconstruction untested.
Phase 2 closed: SQLite telemetry and deterministic evidence tools; 16 local synthetic tests and all 20 Codespaces regression tests passed at f03c69e. Phase 3 Agentic RAG integration next.
See [Phase 1 setup](docs/PHASE1_SETUP.md) and [Phase 2 telemetry](docs/PHASE2_TELEMETRY.md). Agent integration, real hardware and scientific research results remain pending. Raw hosted generation smoke passed (see below). Revised scope requires supervisor approval.

Pre-Phase 3 original NVIDIA model selection was superseded after HTTP 410; see [model selection](docs/MODEL_SELECTION.md). Supervisor approval reported by user; actual results still require verification.

Pre-Phase 3 verification instructions: [provider, dataset and hardware gates](docs/PRE_PHASE3_VERIFICATION.md). Original CSV integrity and advanced temporal audit passed in user Codespaces output; five-minute grid verified, no complete UTC calendar days. Replay window feasibility and hardware tests pending.

**Current provider update:** original NVIDIA endpoints deprecated (HTTP 410); revised selection is Groq GPT-OSS-120B and NVIDIA Nemotron 3.5 Embed 1B. Both independent smoke gates passed in user Codespaces transcripts on 2026-11-30; dataset and hardware gates remain pending. Follow current [model selection](docs/MODEL_SELECTION.md), not historical setup.

**Development replay update:** verified user Codespaces transcript at a3ec75b: profiler self-test and historical ingestion/mask checks passed, 180 full and 72 reduced rows. See [replay development](docs/REPLAY_DEVELOPMENT.md). Hardware pathway, MLflow and noise scope remain pending before Phase 3; no held-out results.

**Phase 3A closed (offline software gate):** Codespaces transcript at 40fab2f reports 34 tests passed, 18 nonfatal warnings, 66 development replay graph invocations PASS across three classrooms and both conditions, zero hosted requests. See [Phase 3A acceptance](docs/PHASE3A_AGENT.md). Phase 3B hosted integration next; scientific evaluation and physical verification pending.

**Phase 3B.1 authored:** [mock-first hosted integration](docs/PHASE3B_AGENT.md). Runtime acceptance pending. No new hosted calls or scientific performance results.

**Phase 3B.1 offline gate PASS:** user Codespaces transcript at f26eecb reports 19 mocked tests, 53 total regression tests and 66 offline replay invocations passed, no hosted requests. Integrated hosted acceptance (Gate 3B.2) remains pending; see docs/PHASE3B_AGENT.md.

**Phase 3B.2 first hosted guideline case PASS:** user transcript at 88745d0 confirms four successful provider responses and exact validated source-grounded answer. Numeric and missing-evidence hosted gates remain pending; no scientific evaluation. See docs/PHASE3B_AGENT.md.

**Phase 3B.2 numeric development case PASS:** paired offline/hosted temperature window at 002c665 matches all evidence and citations. Missing-evidence and combined hosted checks pending; no scientific evaluation.

**Phase 3B.2 missing-evidence development case PASS:** user transcript at aae6129 confirms reduced PM2.5 latest request abstains with null value and no generated answer, one planning call. Matched full-condition and combined assessment checks pending; no scientific evaluation.

**Phase 3B.2 matched full/reduced development check PASS:** full latest PM2.5 case at ee2e0b5 returned validated 2.19 ug/m3 historical evidence; reduced case correctly abstained. Combined 24h assessment gate pending. No scientific evaluation.

**Phase 3B.2 scoped hosted development gate PASS:** five planned cases, final tested commit 786e74b; 12 successful API responses, including combined assessment with appropriate abstention. Formal scientific evaluation not started. Next [Phase 4A evaluation preparation](docs/PHASE4_EVALUATION.md).


## 2026-12-03 — Step 9.17.2 pre-inference methodological amendment

User explicitly directs researcher-authorized exploratory pilot with AI-assisted methodological/code review and final supervisor review, not additional external execution prerequisites. Remote main verified at 9ec3cef; previous runtime acceptance 232 tests at 1895fef, user transcript only. No institutional pre-execution approval requirement established. Prior independent spot-check/full-review gate superseded by PHASE4_PROTOCOL_CANDIDATE.md amendment; preserve earlier 12 student approvals/48 pending and uncompleted independent packet, no invented approvals. Automated audit previously checked 60 labels, raw/replay reconciliation 36 measurement labels, 36 guideline scope checks (12 overlap); audit reuses policy, no independent validation, local actual labels not accessed here. Review design and rubric preserved: 30 questions x 2 conditions x 3 systems, 180 scheduled; common explicit primary judgments, failures/unrun retained, no missing-pollutant prediction or compliance claims. Unknown NVIDIA daily allowance is a documented residual limitation; no paid fallback, existing conservative caps and stop-on-denial unchanged. Supervisor reviews completed work; if actual institutional pre-approval requirement is established comply. No held-out outputs, no freeze, no hosted requests. Amended runner and tests authored; runtime pending. Next: clean fast-forward, activate existing .venv, run targeted authorization tests and full backend regression because code changed; then preflight once, migrate existing ignored authorization JSON truthfully (do not regenerate labels/worksheet/template), freeze and start 3-run batch only with current free-only account confirmation. Do not commit during frozen execution. No repeated external review loops.
