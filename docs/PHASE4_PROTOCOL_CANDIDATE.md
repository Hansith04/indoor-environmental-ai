# Comparative pilot protocol — researcher authorization and freeze pending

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

## Reference review amendment — 2026-12-03 (before held-out inference)

The student researcher explicitly directed removal of non-institutional external approval gates; supervisor general support and final project review are user-reported, not specific approval or independent validation. No institutional pre-execution sign-off requirement has been established in the repository. If one is established, comply with it. This amendment replaces the earlier proposed mandatory full human or independent spot review for this exploratory pilot.

- Use the existing pinned 60-label reference set and successful automated consistency/source reconciliation: 36 measurement labels against raw/replay and 36 guideline-scope checks (12 overlap), plus 12 recorded student approvals and 48 pending at the previous audit. Retain all worksheet decisions and the uncompleted independent spot-check packet; do not relabel pending rows as approved.
- AI-assisted technical review inspected the audit method, reference policy, rubric and execution gates; local reference values were not independently inspected in this session. Recompute the existing read-only audit during final candidate/freeze; require 60 checked, no unresolved corrections, unchanged worksheet and artifact pins. Stop on discrepancy.
- The reference algorithm is separate from model output but audit recomputation reuses the reference policy, and guideline mapping was previously AI source-checked. No independent human validation, inter-rater reliability or reference accuracy estimate is claimed. Some reference excerpts were shared in prior project chat; keep all labels/chat outside evaluated system inputs and avoid output-driven changes.
- Researcher accepts the fixed rubric, limitations and free-only policy before inference. Supervisor review of completed project/results remains pending. This is a controlled exploratory comparison against operational reference labels, not externally validated ground truth.

## Scoring and analysis

Primary: same prespecified rubric for A/B/C, explicit scorer judgment of actual completed responses including abstention explanations. To avoid asymmetric assessment, use explicit judgments across all three systems for primary analysis; structured C checks are supplementary suggestions/sensitivity only, not automatic primary judgments. Human/AI-assisted scorer provenance explicit. Blind system identity where feasible, but output format may reveal system; report limitation. No LLM judge required.
- Supported coverage on reference-answerable planned runs; appropriate abstention on reference-unanswerable planned runs. Failed/unrun are no success in planned denominator; separately report counts and completed-only sensitivity.
- Numerical tolerance max(0.01 canonical units, 1e-6 * abs(reference)); count exact; compare all required fields, interval and provenance. Guideline authority, metric, period, threshold, unit and applicability caveat. Citation existence alone not grounding; strict all required telemetry IDs for supported numeric answer; unsupported claims and citation metrics separately.
- Raw retrieval recall@2 for B/C relevant cases; skipped vs failed vs missed, accepted IDs for C separately. A retrieval N/A. Latency around dispatch; actual provider attempts/returned model/status and usage, failed runs retained, no invented costs.
- Paired descriptive contrasts by category and condition; common answerability strata for condition contrasts and report changes in answerability separately. No population-level causal claims. Document pilot limitations, scorer provenance and independent supervisor verification.

## Free-tier and execution gate

Public Groq limits checked 2026-12-03: GPT-OSS-120B free plan 30 RPM, 1000 RPD, 8000 TPM, 200000 TPD; user-reported configured organization limits match these ceilings, no project-specific restriction, billing disabled; actual remaining quota may differ (https://console.groq.com/docs/rate-limits). NVIDIA model marked Free Endpoint (https://build.nvidia.com/nvidia/nemotron-3_5-embed-1b/modelcard); user-reported account maximum up to 40 RPM; daily allowance undisclosed. Researcher explicitly accepts unknown daily allowance with stop-on-denial; no claim of unlimited entitlement. No payment method/upgrade or paid tier authorized.
Upper request ceilings 240 Groq and 144 NVIDIA, not actual requests. Record free-plan status and remaining account-specific quotas without secret keys; no other concurrent account traffic during batches where feasible. Budget conservatively; byte-based reservation is not tokenizer or billing proof. Actual runner must preflight headroom, retain durable reservations/results, stop on quota/payment/provider uncertainty, no silent retry/model switch. Separate mock and real artifacts.
Read-only preflight script checks local source/replay/reference/corpus and worksheet integrity, implementation digests and key presence without network; candidate digest is not freeze or authorization. Before actual inference, runtime-test amended gate, confirm free-only account status and available quota where observable, record researcher acceptance of the rubric and unknown daily NVIDIA allowance, and freeze the candidate. No authorization inferred from this document or preflight result.
