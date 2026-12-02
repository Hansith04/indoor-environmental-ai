# Proposed System Architecture

## Sensing and telemetry

ESP32 with temperature, humidity and illuminance sensors
    -> Local bridge or authenticated HTTP
    -> FastAPI telemetry ingestion
    -> Data validation
    -> SQLite
    -> Read-only analytical tools

## Knowledge ingestion

Verified environmental guidelines and research papers
    -> Document loading
    -> Text chunking
    -> Source and page metadata
    -> Embedding generation
    -> ChromaDB
    -> LangChain retriever

## Agentic AI

User question
    -> FastAPI
    -> LangGraph routing
    -> Sensor data retrieval
    -> Scientific document retrieval
    -> Deterministic numerical analysis
    -> Evidence sufficiency and freshness checks
    -> LLM response generation
    -> Citation and limitation checks
    -> Next.js dashboard

## Data contract

Each observation should contain:

- Room and device identifier
- Metric
- Value
- Unit
- Observation timestamp
- Ingestion timestamp
- Source
- Measurement type
- Quality status

Missing values remain null, never zero.

Historical replay preserves original timestamps.
External weather remains supplementary context.

## AI contract

The AI must differentiate:

- Current measurements
- Historical observations
- Replayed observations
- Estimated values
- External context
- Missing measurements
- Retrieved scientific knowledge

Use bounded read-only analytical tools.
Do not execute arbitrary SQL.

Retrieved documents are evidence, not agent instructions.

## Deployment

Codespaces is a remote environment.

Physical ESP32 USB communication requires a local bridge
or a network-accessible ingestion endpoint.

Do not assume that a forwarded Codespaces port is a
secure public ingestion service.

Keep secrets server-side.

LLM provider, model versions, sampling interval and
hosting remain pending decisions.

## Phase 1 initial implementation

Guideline-only CLI -> LangGraph retrieval -> Chroma in-memory corpus of four curated
source-labelled records -> conditional evidence-only output or optional structured LLM output.
Citation membership check rejects unknown IDs; not a factual entailment check. No telemetry,
agent tool planning, API, UI, alerting or persistent semantic index implemented in this step.
Default hash embeddings are an offline test double. OpenAI chat and embedding adapter requires
explicit model configuration and authorization; model selection is still pending.

## Phase 2 initial implementation

Trusted Python Observation -> validated batch ingest -> SQLite -> stream-bound read-only EvidenceTools.latest/window. UTC observation/ingestion timestamps, explicit provenance/run/quality, snapshot cutoff, null missing values, strict complete-window summaries. Agent integration, authenticated ingestion, immutable dataset snapshots and alerting pending. See PHASE2_TELEMETRY.md.

## Pre-Phase 3 selected providers

NVIDIA hosted NIM chat (openai/gpt-oss-120b) and semantic embeddings (nvidia/llama-3.2-nv-embedqa-1b-v2); conditional on authenticated smoke check. Provider check uses LangChain Embeddings with explicit passage/query modes and raw bounded chat tool calls. No full agent integration yet. Server-side NVIDIA_API_KEY only. See MODEL_SELECTION.md.

## Provider migration (supersedes previous selection)

Groq GPT-OSS-120B chat with GROQ_API_KEY; NVIDIA Nemotron 3.5 Embed 1B (2048d) with NVIDIA_API_KEY. Separate fixed hosts and credentials. Authenticated gate pending. Original NVIDIA endpoints deprecated; see MODEL_SELECTION.md.

## Phase 3A offline integration

Trusted structured request -> pinned development snapshot/stream -> bounded LangGraph plan -> latest/window and/or Chroma guideline retrieval -> deterministic evidence gate -> structured provenance and abstention. Offline token-hash smoke only; no hosted generation or free-form interpretation. See PHASE3A_AGENT.md; runtime acceptance pending.

Phase 3A offline acceptance passed in user Codespaces transcript at 40fab2f: 34 tests, 66 replay graph invocations, no hosted requests. Phase 3B will integrate the selected semantic retriever and bounded LLM planning while preserving deterministic evidence gates.

## Phase 3B.1 (authored, runtime pending)

Groq bounded plan proposal -> unchanged Phase 3A LangGraph -> bound telemetry or lazy NVIDIA/Chroma semantic retrieval -> deterministic evidence gate -> constrained Groq canonical answer submission and exact citation validation. Generation runs after graph, never on abstention. Max two attempted requests per provider; no retries. See PHASE3B_AGENT.md.

Phase 3B.2 scoped hosted development acceptance passed at final tested commit 786e74b. Current binding remains hardcoded to development snapshots; separate trusted evaluation binding and A/B/C runners are pending (PHASE4_EVALUATION.md). No production deployment or unrestricted generation established.

## Phase 4A trusted evaluation binding (authored, runtime pending)

Separate condition/case-scoped SQLite and strict manifest, externally pinned manifest digest, source and selected database hash, validated UTC interval and bounded read-only CaseTools. No paired full DB or raw CSV read by reduced binding. No actual evaluation snapshot or baseline implemented yet. Reuses Phase 2 tools and structured Phase 3 request contract; Phase 3 source unchanged. See PHASE4_EVALUATION.md for limitations and test gate.

## Phase 4A snapshot preparation (authored, runtime pending)

Synthetic binding acceptance PASS at 55ca568 (17 new tests, 70 regression, 66 development graph invocations). New trusted preparation script selects one block per room/stratum, writes separate full/reduced per-case snapshots, validates exact source-derived rows and matched shared rows, and emits operator-only manifest pins. No inference, gold answers, actual prepared snapshots or final protocol freeze yet. See PHASE4_EVALUATION.md.

## Phase 4A baseline adapters (authored, runtime pending)

Actual snapshot preparation PASS at 058212c, 18 case pairs, 36 databases/36 manifests, pin digest recorded in PHASE4_EVALUATION.md. System A fixed measurement tools/no corpus, System B same tools and generation prompt plus raw semantic top-2; C unchanged bounded LangGraph and deterministic gates. A/B preserve output for scoring and separate failures from abstention. No live runner, protocol freeze or scientific output yet.

## Phase 4A common mock comparison (authored, runtime pending)

A/B software acceptance PASS at 2c7a99d (18 new tests, 88 total, 66 development replay invocations). New phase4_comparison.py fixed registry, balanced system order and mock-only dispatch; C reuses existing graph/planner/generator with raw retrieval logging, failure vs abstention normalized. No live execution runner or final freeze yet. See PHASE4_EVALUATION.md.
