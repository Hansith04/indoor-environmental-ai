# Phase 3B — Hosted adapters, mock-first gate

Base 1213aee; Phase 3A offline acceptance at 40fab2f unchanged.

- NVIDIA Nemotron 3.5 Embed 1B: 2048-dimensional normalized passage/query vectors, fresh Chroma index of four curated records, top 2 with exact trusted text/metadata/ID, metric/authority/period validation.
- Groq GPT-OSS-120B proposes one select_tools function with an ordered list. Phase 3A validates exact required coverage; no SQL, arbitrary paths, room/time/condition overrides or additional tools.
- Existing graph executes bound tools and deterministic evidence checks. Only on non-abstention, a post-graph wrapper asks Groq to submit a canonical evidence-derived statement and all evidence IDs. Exact equality rejects additions and false citations. This is constrained reproduction, not unrestricted generation or general entailment validation. Assessment always abstains.
- CLI binds only frozen public development replay; synthetic fixtures for tests. No private live telemetry, raw CSV or held-out labels sent. Fixed endpoints, two attempted calls per provider per run, no retries/fallback. Audit actual model, usage where supplied, HTTP status and latency. Explicit free-tier flag and scoped keys; flag cannot guarantee billing.
- Reuses existing provider_check.py and dependencies. References previously recorded in MODEL_SELECTION.md. No new provider requests made.

## Gate 3B.1 — offline first

From existing Codespace, clean working tree:

~~~bash
git status
git pull --ff-only origin main
git log -1 --oneline
source .venv/bin/activate
python -m pip check
python -m pytest -q backend/tests/test_phase3b.py
python -m pytest -q backend/tests
python scripts/check_phase3a_replay.py
~~~

19 new parameterized test cases expected, 53 total regression cases expected; actual counts and outcomes pending. HTTP MockTransport tests exercise response parsing and real graph with synthetic fixtures. Existing replay check remains offline. Do not recreate replay. Send terminal transcript before proceeding. No assistant Codespaces shell or independent runtime verification.

## Gate 3B.2 — only after offline acceptance and actual free quota confirmation

Proposed first bounded development invocation, NOT yet authorized to run:

~~~bash
python -m backend.app.ai.phase3b --confirm-free-tier --condition reduced --room turing --intent guideline --metric pm25 --hours 24
~~~

Expect matching SL2022-T2-PM25 and canonical answer, at most four requests. Stop on failure/payment/quota uncertainty. Subsequent numeric and missing/assessment cases require separate review. No held-out tests until protocol freeze. Hardware, noise/MLflow and supervisor verification remain pending. No scientific accuracy or compliance claims.

## Phase 3B.1 acceptance — 2026-11-30

User-provided Codespaces transcript: clean tree before fast-forward 1213aee to f26eecb, HEAD f26eecb on main/origin/main, active .venv. pip check: No broken requirements found. Targeted mocked provider tests: 19 passed, 18 warnings in 1.65s. Full backend regression: 53 passed, 18 warnings in 1.95s. Warnings: 17 LangSmith and 1 Chroma asyncio.iscoroutinefunction deprecations, nonfatal. scripts/check_phase3a_replay.py: PASS, 66 offline development graph invocations across Olivetti, Turing and Von Neumann, full/reduced, scientific_evaluation false, hosted_requests 0. Mocked tests use synthetic fixtures and HTTP mocks, not hosted model behavior. User transcript only, no independent runtime execution. Phase 3B.1 software gate PASS at tested commit f26eecb; Phase 3B.2 hosted integration remains pending. No research accuracy or live sensor claims. User pausing session to shut down laptop; stop (not delete) Codespace to preserve environment and replay. Next session: sync clean main, activate existing .venv, confirm actual free-tier quota/account billing for both providers, then run the single guideline-only Gate 3B.2 command in PHASE3B_AGENT.md and report safe output. No payment, retries, held-out runs or replay recreation. Hardware, MLflow/noise and supervisor verification remain pending.
