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
