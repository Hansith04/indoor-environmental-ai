# Scientific Decision Review

## Verdict definitions

PASS:
Scientifically justified for the stated purpose.

CONDITIONAL:
Potentially appropriate, but further evidence is required.

FAIL:
Scientifically inappropriate or unsupported.

## 2026-11-30 — Phase 0

| Decision | Verdict |
|---|---|
| Agentic RAG decision support | PASS as proposed design |
| Matched baseline comparisons | PASS as proposed design |
| Deliberate sensor-data masking | PASS as proposed design |
| Proposed research gap | CONDITIONAL |
| Local hardware functionality | CONDITIONAL |
| Thirty-question pilot adequacy | CONDITIONAL |
| Next.js and FastAPI architecture | CONDITIONAL |
| Sensor cost reduction claims | CONDITIONAL |
| Supervisor approval | CONDITIONAL |
| Claiming RAG replaces sensors | FAIL |
| Outdoor data as indoor ground truth | FAIL |

These verdicts evaluate proposed methods, not proven
experimental performance.

## Future review template

- Date:
- Decision:
- Research justification:
- Literature:
- Alternatives:
- Selected method:
- Acceptance criteria:
- Observed results:
- Limitations:
- Verdict:
- Next action:

## 2026-11-30 — Phase 1 initial foundation and setup

| Decision | Alternatives / justification | Acceptance criterion | Verdict |
|---|---|---|---|
| Narrow gap to incomplete measurement reliability | Arslan 2025 and Mountzouris 2026 establish prior indoor RAG work; avoid first-of-kind claims | Broader search and supervisor approval | CONDITIONAL |
| Separate guideline sets and averaging periods | Official SL 2022 Table 2 and WHO 2021 summary; avoid mixing household and public-place guidance | Source, metric, unit, window, coverage and applicability verified before comparison | PASS as design; no implementation of comparisons |
| Missing pollutant values remain unknown | No validated virtual sensing available | No invented values; tests for stale/missing evidence in later phase | PASS as design |
| Hash embeddings for smoke only | Avoid paid credentials or model downloads; not semantic retrieval | Expected source ID retrieved and graph tests pass | CONDITIONAL pending run |
| OpenAI adapter opt-in; local/other provider alternative | Existing integration docs; cost and access unconfirmed | Explicit approval, accessible model IDs, successful request and cost recording | CONDITIONAL |
| Bounded LangGraph orchestration | Easier to audit than unrestricted autonomous tools; current graph is routing infrastructure, not full agent | Real tool selection, data sufficiency and trace tests, matched A/B/C pilot | CONDITIONAL |
| Human-reviewed paired pilot | RAGAs/ARES motivate separate evaluation dimensions | Held-out cases, reference evidence, transparent scoring; supervisor verification | CONDITIONAL |
| Claim that valid citation ID proves faithfulness | ID check alone cannot verify meaning | Human claim-to-source review | FAIL |

Observed results: repository audit and literature checks only. Code and tests authored;
dependency installation, execution, provider access, telemetry and scientific evaluation not
verified. No model metrics or sensor measurements generated.

## 2026-11-30 — Phase 1 runtime verification

| Decision/check | Evidence | Verdict |
|---|---|---|
| Dependency compatibility | User-provided pip check: no broken requirements | PASS in reported environment |
| Smoke retrieval and conditional graph | Four tests passed; expected SL and WHO IDs returned | PASS for infrastructure only |
| Python 3.14 compatibility | 18 deprecation warnings, no test failures | PASS for current smoke run; exact version and lock pending |
| Semantic retrieval and LLM faithfulness | Token hashing only; answer and llm_model null | CONDITIONAL, untested |
| Claiming four infrastructure tests demonstrate research accuracy | No held-out comparative evaluation | FAIL |

Provenance: user-provided Codespaces transcript, 2026-11-30. No independent rerun by assistant. Runtime 1.32 s is pytest suite duration, not RAG inference latency. No sensor measurements or model evaluation results.

## 2026-11-30 — Environment reproducibility checkpoint

- Observed (user Codespaces transcript): Python 3.14.2; langchain-core 1.8.5; langgraph 1.2.24; langchain-chroma 1.2.0; langchain-openai 1.8.5; chromadb 1.5.9.
- PASS: exact core versions recorded; local freeze command completed and reference-pattern screen returned no matches.
- CONDITIONAL: full dependency lock not yet inspected remotely or committed; clean-environment reconstruction untested. Retain verified Python 3.14.2 despite nonfatal deprecations; document platform limitations. No new scientific performance evidence.

## 2026-11-30 — Phase 2 telemetry checkpoint

| Decision | Rationale and acceptance | Verdict |
|---|---|---|
| Dependency lock | Remote 109 pinned entries, exact core versions match transcript; fresh reconstruction untested | PASS for repository checkpoint |
| SQLite vs vector retrieval for measurements | Bound SQL and explicit units/timestamps; deterministic numeric tests | PASS for local infrastructure |
| Explicit provenance and snapshot cutoff | Prevent source mixing and future leakage; tested simulated live cutoff, synthetic stream | PASS for tested cases; real source provenance and frozen dataset pending |
| Null missing/stale/invalid evidence | Avoid invented values; unit tests cover missing and stale paths | PASS for tested cases |
| Strict 100% regular window | EPA QA guidance motivates completeness; exact-grid policy deliberately conservative, not a regulatory requirement | CONDITIONAL for real data; PASS for tested synthetic cases |
| 300-second freshness default | Engineering placeholder; tune by validated cadence and use case | CONDITIONAL |
| Treat arithmetic sample mean as proof of safety or compliance | Requires validated sampling/averaging and applicable guidance | FAIL |

Observed: 16 local synthetic-fixture tests passed in 0.10s on Python 3.13.5. Full Codespaces regression on locked environment pending. No actual sensor accuracy, measurements, LLM generation or scientific comparison. See PHASE2_TELEMETRY.md for implementation sources and limitations.

## 2026-11-30 — Revised deadline review

- User reports extension to 15 December. CONDITIONAL: revised milestones are planning targets; no new experimental evidence. Use extra time for verified sensor provenance, accessible model selection, held-out matched comparisons and supervisor review rather than adding unrelated scope.
- Phase 2 Codespaces regression remains pending: commands reported executed, no output supplied. Do not infer pass from execution.

## 2026-11-30 — Phase 2 regression verification

- PASS (software gate): user-provided Codespaces transcript at f03c69e confirms pip check clean and 20 tests passed in 2.25s; 18 nonfatal dependency deprecation warnings.
- CONDITIONAL: real sensor quality, cadence policy, immutable data snapshots, model selection, semantic retrieval, agent tool selection, and held-out scientific evaluation remain unverified.
- FAIL: interpreting software test pass rate as scientific model accuracy or sensor accuracy. Test suite duration is not inference latency. No independent rerun claimed in this checkpoint.

## 2026-11-30 — Pre-Phase 3 model selection

| Decision | Verdict |
|---|---|
| GPT-OSS-120B on NVIDIA | CONDITIONAL: model card and native tool API documented; authenticated gate pending |
| NV-EmbedQA 1B v2 | CONDITIONAL: dense technical QA retrieval rationale, distinct modes; domain relevance and access pending |
| Fixed model/provider/settings across A/B/C | PASS as design; record actual revision limitations |
| Free hosted access | CONDITIONAL: developer terms documented; account-specific limits and credentials unverified |
| Claim vendor benchmarks establish local model accuracy | FAIL |
| Urbino replay candidate | CONDITIONAL: DOI and CC BY 4.0 checked; CSV schema, units and timing audit required |
| Supervisor scope approval | User-reported; final result verification and MLflow status pending |

No model requests, no new experimental results. See MODEL_SELECTION.md for sources, alternatives, settings and acceptance criteria.

## 2026-11-30 — Pre-Phase 3 blocker audit

- PASS: official version, attribution license and publisher file checksums verified at https://zenodo.org/records/17487080.
- CONDITIONAL: actual CSV bytes unavailable to assistant; row counts, unit mapping, timezone, completeness and applicability unverified. Preliminary audit script authored, not run.
- CONDITIONAL: NVIDIA authenticated access and tool roundtrip pending; no requests in this session.
- CONDITIONAL: documented ESP32/DHT22/BH1750/PMS7003 inventory, no physical inspection or test results. Functional check does not establish calibrated accuracy.
- FAIL: treating earlier development data or replay as physical local sensor evidence. No new results.

## 2026-11-30 — Hosted endpoint migration

- FAIL for original hosted access gate: HTTP 410 in user transcript; key presence only. LLM not reached. NVIDIA catalog deprecation verified.
- CONDITIONAL: Groq GPT-OSS-120B and NVIDIA Nemotron 3.5 Embed 1B documented hosted access; authenticated independent gates pending. Free plan entitlement and preview availability uncertain.
- PASS as design: migrate before held-out evaluation, preserve same LLM/settings across A/B/C and embeddings/corpus across B/C; rebuild index. No comparative performance claim.

## 2026-11-30 — Semantic embedding access verification

- PASS for software/provider gate: User-provided Codespaces transcript (2026-11-30): active .venv, Python 3.14.2, executable /workspaces/indoor-environmental-ai/.venv/bin/python, pip check clean, langchain-core 1.8.5, NVIDIA key presence True. `python -m backend.app.ai.provider_check --stage embeddings` passed passage/query calls, 2048-dimensional semantic retrieval with nvidia/nemotron-3.5-embed-1b; ranked IDs SL2022-T2-PM25, SL2022-T2-PM10. Expected ID rank 1, top-two gate PASS. No independent rerun; local HEAD not supplied with this transcript. One development query, four-record corpus, not held-out accuracy or full agent validation. Account quota/cost not established.
- CONDITIONAL: held-out retrieval performance, repeatability, quotas, Groq tool calling and scientific comparison remain pending.
- FAIL: interpreting this smoke query as general retrieval accuracy or validated indoor measurement capability.

## 2026-11-30 — Groq LLM access and tool roundtrip

- PASS for provider/protocol smoke: User Codespaces transcript (2026-11-30) confirms clean tree before fast-forward from 4d1c473 to 91e645b, active .venv, GROQ_API_KEY presence True. `python -m backend.app.ai.provider_check --stage llm`: PASS. Both requested and returned model openai/gpt-oss-120b. First request auto tool choice: finish_reason tool_calls, 0.495 s, 152 prompt + 28 completion = 180 tokens (8 reasoning tokens reported); expected get_test_marker with empty arguments passed. Second request tool_choice none: finish_reason stop, 0.235 s, 180 prompt + 21 completion = 201 tokens; marker roundtrip passed. Sum of two request latencies 0.730 s, 381 total tokens (332 prompt, 49 completion). Script supplies fixed harmless marker, not a real telemetry tool. Raw API smoke, not LangGraph integration, full application latency, held-out accuracy or scientific results. No independent rerun; account quota, billing and repeatability not verified.
- CONDITIONAL: actual environmental tool selection, grounded answers, abstention, held-out retrieval, repeatability and cost/quotas. Both candidate models now accessible in reported environment.
- FAIL: treating the test-marker response or two request latencies as evidence of scientific accuracy or end-to-end system performance.
