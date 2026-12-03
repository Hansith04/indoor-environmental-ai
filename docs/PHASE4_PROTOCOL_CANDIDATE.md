# Proposed final comparative pilot — approval pending

Date: 2026-12-03. This document is a candidate, not a frozen or approved protocol.
No held-out model outputs have been generated.

## Experimental design

- RQ1 A vs B: same GPT-OSS-120B, structured requests, deterministic telemetry tools and baseline prompt; B adds raw top-two guideline retrieval.
- RQ2 B vs C: combined effect of bounded LangGraph planning, relevance filtering, evidence sufficiency checks and canonical generation/abstention. Not the isolated effect of orchestration.
- RQ3 full vs reduced: same historical windows; reduced retains temperature and humidity only. Mask CO2/PM2.5/PM10; never reconstruct missing values. Historic classroom data from Urbino, not live Sri Lankan readings.
- RQ4 descriptive latency and request usage; physical sensor costs only when evidenced separately.
- 30 structured questions, five categories, three rooms; 2 conditions x 3 systems, 180 scheduled runs, one repetition, existing rotated order. Use existing pinned snapshots, registry and four-record corpus, no data regeneration. Full 15/15 and reduced 9/21 answerable/unanswerable labels per system. Not 180 independent observations.
- Keep prompts, model IDs (Groq openai/gpt-oss-120b, NVIDIA nvidia/nemotron-3.5-embed-1b), temperature 0, reasoning low, completion cap 1024, embedding dimension 2048 and top-k 2 as already implemented. Hosted model revisions may be opaque.
- All combined assessment cases lack sufficient evidence. No compliance or safety verdict, no local calibration or pollutant prediction claim.

## Reference review amendment requested

Existing rule requires genuine per-label review. Proposed replacement requires explicit supervisor acceptance BEFORE inference:
1. Retain original draft and worksheet. The 60-label machine audit passed; 12 student approvals, 48 pending at last audit; no independent validation claimed.
2. An independent reviewer inspects six paired questions (12 labels) selected deterministically before output generation: one per each of five categories plus one additional numerical pollutant question; cover all three rooms, full/reduced, available/missing/stale, guideline match/mismatch and natural gaps. Proposed identifiers OL-N2, TU-N2, VN-C1, TU-M2, OL-G1, VN-X1 (actual statuses verified by operator before approval; if stale coverage or scope is missing, revise selection before approval, not after seeing outputs).
3. Verify original source, interval, units, availability and masking, arithmetic where applicable, or official guideline metric/authority/period and corpus-only scope. Record actual reviewer, date and evidence notes locally; no AI fabricated approvals. If any discrepancy arises, halt, investigate affected stratum and redo checks before revised freeze.
4. Disclose that machine checks reuse reference policy, the spot check is not complete independent validation, and some reference excerpts were previously shared in project chat; evaluated systems must never receive reference data or this chat. No statistical claim of reference accuracy from small spot sample.
5. Supervisor may approve, amend or reject this proposal. Until documented approval or genuine original review completion, existing gate remains.

## Scoring and analysis

Primary: same prespecified rubric for A/B/C, explicit scorer judgment of actual completed responses including abstention explanations. To avoid asymmetric assessment, use explicit judgments across all three systems for primary analysis; structured C checks are supplementary suggestions/sensitivity only, not automatic primary judgments. Human/AI-assisted scorer provenance explicit. Blind system identity where feasible, but output format may reveal system; report limitation. No LLM judge required.
- Supported coverage on reference-answerable planned runs; appropriate abstention on reference-unanswerable planned runs. Failed/unrun are no success in planned denominator; separately report counts and completed-only sensitivity.
- Numerical tolerance max(0.01 canonical units, 1e-6 * abs(reference)); count exact; compare all required fields, interval and provenance. Guideline authority, metric, period, threshold, unit and applicability caveat. Citation existence alone not grounding; strict all required telemetry IDs for supported numeric answer; unsupported claims and citation metrics separately.
- Raw retrieval recall@2 for B/C relevant cases; skipped vs failed vs missed, accepted IDs for C separately. A retrieval N/A. Latency around dispatch; actual provider attempts/returned model/status and usage, failed runs retained, no invented costs.
- Paired descriptive contrasts by category and condition; common answerability strata for condition contrasts and report changes in answerability separately. No population-level causal claims. Document pilot limitations, scorer provenance and independent supervisor verification.

## Free-tier and execution gate

Public Groq limits checked 2026-12-03: GPT-OSS-120B free plan 30 RPM, 1000 RPD, 8000 TPM, 200000 TPD; actual organization limits may differ (https://console.groq.com/docs/rate-limits). NVIDIA model marked Free Endpoint (https://build.nvidia.com/nvidia/nemotron-3_5-embed-1b/modelcard); account quotas not verified. No payment method/upgrade or paid tier authorized.
Upper request ceilings 240 Groq and 144 NVIDIA, not actual requests. Record free-plan status and remaining account-specific quotas without secret keys; no other concurrent account traffic during batches where feasible. Budget conservatively; byte-based reservation is not tokenizer or billing proof. Actual runner must preflight headroom, retain durable reservations/results, stop on quota/payment/provider uncertainty, no silent retry/model switch. Separate mock and real artifacts.
Read-only preflight script checks local source/replay/reference/corpus and worksheet integrity, implementation digests and key presence without network; candidate digest is not freeze or authorization. Before actual inference, finalize review method, verify account quota, implement and runtime-test real runner and final protocol pin. No authorization inferred from this document or preflight result.
