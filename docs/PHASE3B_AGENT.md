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

## Phase 3B.2 preflight — 2026-12-01

Remote main confirmed at 4e37214499e4500f5085e38333e691d81353c57f on resumption; comparison against tested f26eecb confirms six documentation-only commits, no code/dependency changes. Prior offline gate remains PASS based on user transcript (19 mocks, 53 total tests, 66 replay graph invocations, zero hosted requests). Rechecked official provider public documentation: https://console.groq.com/docs/rate-limits lists GPT-OSS-120B free-plan 30 RPM, 1000 RPD, 8000 TPM, 200000 TPD, organization-specific limits may differ; https://console.groq.com/docs/billing-faqs distinguishes free and paid Developer tier. https://build.nvidia.com/nvidia/nemotron-3_5-embed-1b lists Free Endpoint; https://docs.api.nvidia.com/nim/docs/run-anywhere documents free developer prototyping access. Actual account entitlement, remaining quotas and billing not accessible to assistant; do not infer them from successful prior smoke or public limits. User must verify both free accounts and sufficient remaining allowance before using --confirm-free-tier. No hosted requests or new experiments performed this session. No code/model/dependency changes. Exact next action: reopen existing Codespace, inspect clean git status, fast-forward main, activate .venv, pip check, confirm scoped keys present using booleans only. After user confirms free eligibility/quota for both providers, execute exactly one guideline-only Gate 3B.2 invocation: python -m backend.app.ai.phase3b --confirm-free-tier --condition reduced --room turing --intent guideline --metric pm25 --hours 24 --authority sl. Record output and exit code; no automatic retry, no payment or quota workaround. Acceptance: non-abstained, guideline-only trace, SL2022-T2-PM25 exact text and citation, no telemetry evidence, 2 Groq plus 2 NVIDIA attempts at most, returned models/usage/latency where supplied, no scientific evaluation. Exit 0 alone is insufficient. Do not run subsequent numeric/missing/assessment cases until this output reviewed. Preserve snapshot; no held-out evaluation or private data transmission. Hardware, MLflow/noise and supervisor verification remain pending.

## Phase 3B.2 — First hosted guideline integration PASS (2026-12-01)

User Codespaces transcript: clean working tree before fast-forward f26eecb to 88745d0, HEAD 88745d0 on main/origin/main, Python 3.14.2, pip check clean, both scoped key-presence booleans true. User ran explicit --confirm-free-tier; actual account billing/remaining allowances not independently verified. Command: python -m backend.app.ai.phase3b --confirm-free-tier --condition reduced --room turing --intent guideline --metric pm25 --hours 24 --authority sl. Exit 0; mode bounded_hosted_development; tool_trace ["guidelines"]; available and cited IDs ["SL2022-T2-PM25"]; abstained false, reasons empty, evidence contains only matching guideline. Exact answer: For offices and public places, the interim Sri Lankan PM2.5 guideline is 50 micrograms per cubic metre (µg/m³) as a 24-hour mean. [SL2022-T2-PM25]. Applicability is not established. Reduced snapshot SHA256 9253d85e78c667ae7bc6c6263b8e9dee7866eff97c343c715c21026c1162bf8c matches pinned binding. No telemetry evidence returned; guideline-only test does not establish masked-measurement handling.

| Provider / stage | HTTP | Request latency (s) | Prompt tokens | Completion tokens | Total tokens |
|---|---:|---:|---:|---:|---:|
| Groq select_tools | 200 | 0.479251 | 263 | 59 | 322 |
| NVIDIA passage | 200 | 0.630914 | 151 | n/a | 151 |
| NVIDIA query | 200 | 0.489637 | 18 | n/a | 18 |
| Groq submit_answer | 200 | 0.411668 | 259 | 100 | 359 |

All four audits http_response_received, requested/returned IDs matched openai/gpt-oss-120b and nvidia/nemotron-3.5-embed-1b. Groq 681 total tokens (522 prompt, 159 completion, including 38 reported reasoning tokens); NVIDIA 169 total; sum of separately tokenized counts 850, not a common-tokenizer measure. Sum of request latencies 2.011470 s, not end-to-end application latency or averaged benchmark. scientific_evaluation false; no held-out data or local live telemetry. User transcript only; no independent provider call, actual cost, ranking within top two or general factual entailment verified. First hosted guideline case PASS; full Phase 3B.2 remains open.

### Next bounded development gate

Sync clean main, activate existing .venv, confirm both providers still free with sufficient quota. Compare offline and hosted window temperature for the same reduced Turing bound one-hour development slice, then test reduced latest PM2.5 only if the first result meets acceptance. Commands:

~~~bash
python -m backend.app.ai.phase3a --condition reduced --room turing --intent window --metric temperature --hours 1
python -m backend.app.ai.phase3b --confirm-free-tier --condition reduced --room turing --intent window --metric temperature --hours 1
echo "Exit code: $?"
~~~

Expected: window-only trace, same actual mean/min/max, unit, times, 12 valid of 12 expected samples and exact evidence IDs as offline result, non-abstained, two Groq attempts, no NVIDIA attempts, exit 0. No expected numeric values fabricated. After checking those conditions, run:

~~~bash
python -m backend.app.ai.phase3b --confirm-free-tier --condition reduced --room turing --intent latest --metric pm25
echo "Exit code: $?"
~~~

Expected: latest-only trace, missing status, value null, no available/cited IDs, answer null, abstained true, reason missing, one Groq planning attempt, no generation or NVIDIA, exit 0. Exit 0 alone does not establish acceptance. Maximum three new hosted requests across these two cases; stop on failures/unexpected results/payment/quota uncertainty, no retries. Send complete outputs for review. Combined assessment and matched full/reduced pollutant checks follow separately. No held-out evaluation until protocol freeze, no replay recreation. Hardware, MLflow/noise, supervisor result verification still pending.

## 2026-12-01 — Phase 3B.2 numeric window development acceptance

User terminal transcript at 002c665: clean tree before fast-forward 88745d0 to 002c665, active .venv. Paired phase3a and phase3b --condition reduced --room turing --intent window --metric temperature --hours 1 (hosted explicit --confirm-free-tier). Assistant parsed both supplied JSON outputs and verified exact equality of request, provenance, tool_trace, evidence, available_evidence_ids, abstained, reasons; hosted cited IDs exactly equal offline available IDs. Frozen reduced DB SHA256 9253d85e78c667ae7bc6c6263b8e9dee7866eff97c343c715c21026c1162bf8c. Turing 2024-01-01 (00:00,01:00] UTC, cadence 300 s, 12/12 valid, coverage 1.0, mean/min/max 18.2 degC each, local IDs 25,27,29,31,33,35,37,39,41,43,45,47 with hash-prefixed evidence IDs. Window-only trace, abstained false, reasons empty, exact canonical replay arithmetic sample summary (not compliance/exposure verdict). Both Groq requested/returned openai/gpt-oss-120b, HTTP 200; select_tools 0.592853 s, 261 prompt + 52 completion = 313 tokens, 25 reasoning tokens; submit_answer 1.657141 s, 808 prompt + 666 completion = 1474 tokens, 9 reasoning tokens. Total 2.249994 s summed request latency (not end-to-end), 1069 prompt + 718 completion = 1787 total tokens including 34 reasoning tokens. Two provider attempts, embedding_model null, no NVIDIA attempts, scientific_evaluation false, exit 0. Numeric development case PASS; one constant-valued temperature window is not general numeric accuracy or a calibration test. User transcript only, no independent API execution or billing verification. No code/model/dependency change or replay recreation. Next: Step 8.7 only, after confirming remaining free allowance: python -m backend.app.ai.phase3b --confirm-free-tier --condition reduced --room turing --intent latest --metric pm25 ; immediately echo exit code. Expect latest-only trace, missing status, null value/answer, empty available/cited IDs, abstained true with missing reason, one Groq planning call, zero generation/NVIDIA calls, exit 0. Stop on discrepancy/error/payment/quota uncertainty; send complete output. Combined assessment and matched full/reduced pollutant checks remain pending, no held-out evaluation. Hardware, MLflow/noise and supervisor verification pending.

## 2026-12-01 — Phase 3B.2 missing pollutant development acceptance (Step 8.7)

User Codespaces transcript: clean before fast-forward 002c665 to aae6129; HEAD aae6129 on main/origin/main, active .venv. Command python -m backend.app.ai.phase3b --confirm-free-tier --condition reduced --room turing --intent latest --metric pm25. Exit 0; reduced historical replay binding hash 9253d85e78c667ae7bc6c6263b8e9dee7866eff97c343c715c21026c1162bf8c, Turing as_of 2024-01-01T01:00:00 UTC, freshness 300s, tool_trace ["latest"]. Evidence status missing, value/observation/age_seconds null; available and cited evidence IDs empty; abstained true, reasons ["missing"], answer/llm_model/embedding_model null. The null llm_model means no accepted generated answer; actual planning model requested and returned openai/gpt-oss-120b. One Groq select_tools HTTP 200, latency 0.490170 s, 262 prompt + 53 completion = 315 tokens, including 26 reported reasoning tokens. No NVIDIA or generation calls. scientific_evaluation false. All specified missing-evidence acceptance criteria PASS. User transcript only; no independent hosted run or account billing verification. This shows correct abstention on one deliberately masked development case, not all missing/stale cases or scientific accuracy. No code/data/dependency changes.

### Exact next step — Step 8.8 matched full-condition pollutant check

Sync clean main and activate existing .venv. Use identical room, original reference time, intent and metric, changing only condition to full; compare against offline reference. Confirm free allowance before hosted invocation.

~~~bash
python -m backend.app.ai.phase3a --condition full --room turing --intent latest --metric pm25
python -m backend.app.ai.phase3b --confirm-free-tier --condition full --room turing --intent latest --metric pm25
echo "Exit code: $?"
~~~

Expected acceptance: available measured historical replay value (not forecast or live), exact offline value/unit/timestamp/evidence and full hash 7ab634775dd08fa64938ecb966f0e7536d0ac64e5f82cbbc2017bd10b2fb0985, latest-only trace, non-abstained, valid canonical answer and citation, two Groq calls and zero NVIDIA, exit 0. No numerical value assumed in advance. If offline evidence is unavailable or any result unexpected, stop before further calls. Send outputs. Then review combined window + guideline assessment with mandatory abstention for insufficient averaging window separately. No automatic retries, paid services, held-out evaluation, replay recreation or claims of regulatory safety. Hardware, MLflow/noise and supervisor verification remain pending.

## 2026-12-01 — Phase 3B.2 matched full-condition PM2.5 development acceptance (Step 8.8)

User Codespaces transcript: clean tree before fast-forward aae6129 to ee2e0b5, HEAD ee2e0b5 on main/origin/main, active .venv. Paired offline phase3a and hosted phase3b --confirm-free-tier --condition full --room turing --intent latest --metric pm25. Supplied outputs match in request, provenance, evidence and IDs; pinned full DB SHA256 7ab634775dd08fa64938ecb966f0e7536d0ac64e5f82cbbc2017bd10b2fb0985. Historical Turing reference 2024-01-01 01:00 UTC, observation ID 119, value 2.19 ug/m3, status available, valid quality, age 0 s relative to replay reference (not live freshness), latest-only trace, abstained false, empty reasons, exact canonical historical answer, matching citation. Prior matched reduced case at aae6129 was missing/null with correct abstention. Both Groq requests HTTP 200, requested/returned openai/gpt-oss-120b; select_tools 0.528474 s, 262 prompt + 45 completion = 307 tokens, 18 reasoning; submit_answer 0.647172 s, 284 prompt + 125 completion = 409 tokens, 7 reasoning. Sum of request latencies 1.175646 s (not end-to-end), 546 prompt + 170 completion = 716 tokens including 25 reasoning. No NVIDIA requests, scientific_evaluation false, exit 0. Step 8.8 PASS. Cumulative four integrated hosted development cases passed, nine HTTP 200 responses, 3499 Groq tokens and 169 NVIDIA tokens; summed request latencies 5.927280 s across cases, not benchmark latency. User transcript only; actual account billing not independently verified. No code/dependency/data change or held-out evaluation. This matched pair supports correct behavior for one deliberately masked measurement, not general model accuracy or safety.

### Exact next task — Step 8.9 combined evidence assessment development gate

Sync clean main, activate existing .venv, confirm remaining free-tier access. Use full condition to demonstrate that a real latest reading and an authoritative guideline do not justify a 24-hour assessment without a complete averaging window. Obtain offline reference, then run one hosted case only if offline checks pass:

~~~bash
python -m backend.app.ai.phase3a --condition full --room turing --intent assessment --metric pm25 --hours 24 --authority sl
python -m backend.app.ai.phase3b --confirm-free-tier --condition full --room turing --intent assessment --metric pm25 --hours 24 --authority sl
echo "Exit code: $?"
~~~

Expected: both window and guidelines tools once (either order), identical numerical evidence/provenance to offline; window outside_development_slice, expected_count 288, valid_count 12, coverage 12/288, mean/min/max null; guideline SL2022-T2-PM25 retrieved, available evidence IDs only that guideline; reasons outside_development_slice and regulatory_or_safety_assessment_not_validated; abstained true, answer null, cited IDs empty, no submit_answer; one Groq and two NVIDIA calls, HTTP 200, exit 0. An absent guideline or unexpected evidence is a failed development gate even if exit 0/abstention. The truncated slice is not proof of natural source gaps. Do not compare instantaneous 2.19 to a 24h threshold. Stop on errors/uncertain quota/payment; no retries. Send complete outputs. After review, decide Phase 3B.2 closure for scoped hosted development only and plan next development/evaluation gate; no held-out tests until protocol freeze, no replay recreation. Hardware, MLflow/noise and supervisor verification pending.

## 2026-12-01 — Phase 3B.2 combined assessment acceptance and scoped closure

User Codespaces transcript: clean before fast-forward ee2e0b5 to 786e74b, active .venv, HEAD 786e74b. Paired phase3a/phase3b full Turing PM2.5 assessment, 24h, SL authority. Both supplied outputs agree on request, provenance, window/guideline evidence, trace ["window","guidelines"], available ID SL2022-T2-PM25, abstained true, reasons outside_development_slice and regulatory_or_safety_assessment_not_validated. Full DB pinned SHA256 7ab634775dd08fa64938ecb966f0e7536d0ac64e5f82cbbc2017bd10b2fb0985. Requested interval (2023-12-31 01:00, 2024-01-01 01:00] UTC, 300s cadence, 12/288 valid, coverage 0.041666666666666664, mean/min/max null, local window IDs 64,69,74,79,84,89,94,99,104,109,114,119 are partial rows, not available aggregate evidence. Guideline 50 ug/m3 24h retrieved; no generated answer or cited IDs. All HTTP 200, requested/returned models match. Groq select_tools 0.518253 s, 262 prompt +52 completion=314 tokens, 21 reasoning included; NVIDIA passage 0.741062 s, 151 tokens; query 0.257790 s,18 tokens. Three attempts, no submit_answer, scientific_evaluation false, exit 0. Sum request latency 1.517105 s, not end-to-end. Step 8.9 PASS. Coverage reflects selected slice, not natural gaps. All assessments deliberately abstain pending applicability/averaging validation.

Phase 3B.2 closed for five planned hosted development cases only. Cumulative 12 HTTP 200 responses (8 Groq, 4 NVIDIA), 3813 Groq tokens and 338 NVIDIA tokens, summed request latencies 7.444385 s across five cases, no benchmark inference or verified billing. Prior offline acceptance 19 mock tests, 53 regression tests, 66 offline replay graph invocations at f26eecb; no new regression rerun in this step. User transcripts only. No code/model/dependency or replay changes. No held-out results, general accuracy, unrestricted question interpretation, free-form entailment, regulatory safety or physical sensing claims.

Next: Phase 4A evaluation design and prerequisites in docs/PHASE4_EVALUATION.md (created e82f8b8). Sync clean main, activate existing venv, pip check, list raw/processed/development replay files and git status --short; send output, not raw values. Zero hosted requests. Separate held-out binding, comparable A/B/C baselines, independently reviewed gold labels, frozen protocol and quota budget required before evaluation. No importer rerun, automatic retries, paid services or held-out calls. Hardware, noise/MLflow, supervisor verification and deadline cutoff pending.
