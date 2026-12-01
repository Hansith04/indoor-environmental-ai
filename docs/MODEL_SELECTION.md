# Pre-Phase 3 — Model selection and access gate (2026-11-30)

## Provider migration — 2026-11-30 (supersedes original provider selection and setup)

User terminal: NVIDIA_API_KEY presence True; original provider_check returned HTTP 410.
Original check calls embeddings before chat. Likely retired embedding endpoint; HTTP 410 alone
does not prove valid credentials. NVIDIA catalog marks NV-EmbedQA 1B v2 and GPT-OSS-120B free
hosted endpoint deprecated. Do not retry retired endpoints.
- https://build.nvidia.com/nvidia/llama-3_2-nv-embedqa-1b-v2
- https://build.nvidia.com/openai/gpt-oss-120b
Revised conditional selections:
- LLM unchanged openai/gpt-oss-120b on Groq (https://api.groq.com/openai/v1),
  GROQ_API_KEY. Official https://console.groq.com/docs/model/openai/gpt-oss-120b and
  https://console.groq.com/docs/tool-use/overview document native local tools (not parallel).
  https://console.groq.com/docs/rate-limits lists free plan 30 RPM, 1000 RPD, 8000 TPM,
  200000 TPD; account entitlement unverified. Use free plan only; no paid upgrade.
- Embedding nvidia/nemotron-3.5-embed-1b, existing NVIDIA_API_KEY and endpoint,
  2048 dimensions, passage/query mode, truncate NONE, float encoding. Hosted preview API:
  https://docs.api.nvidia.com/nim/reference/nvidia-nemotron-3_5-embed-1b and
  https://build.nvidia.com/nvidia/nemotron-3_5-embed-1b/apireference.
  Vendor reports distillation for multilingual text/image retrieval; use text only.
  Retain conservative short chunks until limits confirmed. Rebuild index; no mixing vectors.
- Same LLM across A/B/C, same new embedding and corpus across B/C; no experimental results yet,
  so migration before evaluation avoids confounding. Record hosted provider/quantization/revision
  limitations and latency/token budgets. No superiority claim.
- Updated provider_check supports --stage embeddings, --stage llm, or default all. Fixed distinct
  hosts/keys, stage-specific errors and no credential printing; no new dependencies. Code authored,
  not execution-tested or authenticated here. Smoke only sends public guideline text/test marker.
- First pull main and run python -m backend.app.ai.provider_check --stage embeddings with existing
  NVIDIA key. Then create Groq free-plan key at https://console.groq.com/keys, save scoped secret
  GROQ_API_KEY in https://github.com/settings/codespaces, stop/reopen Codespace and activate venv.
  Run python -m backend.app.ai.provider_check --stage llm. Share safe outputs. Stop for payment,
  HTTP 410 or other failure; no blind retries. Both gates required before agent implementation.

## NVIDIA embedding acceptance record — 2026-11-30

User-provided Codespaces transcript (2026-11-30): active .venv, Python 3.14.2, executable /workspaces/indoor-environmental-ai/.venv/bin/python, pip check clean, langchain-core 1.8.5, NVIDIA key presence True. `python -m backend.app.ai.provider_check --stage embeddings` passed passage/query calls, 2048-dimensional semantic retrieval with nvidia/nemotron-3.5-embed-1b; ranked IDs SL2022-T2-PM25, SL2022-T2-PM10. Expected ID rank 1, top-two gate PASS. No independent rerun; local HEAD not supplied with this transcript. One development query, four-record corpus, not held-out accuracy or full agent validation. Account quota/cost not established.

Groq gate subsequently passed (see below).

## Groq LLM acceptance record — 2026-11-30

User Codespaces transcript (2026-11-30) confirms clean tree before fast-forward from 4d1c473 to 91e645b, active .venv, GROQ_API_KEY presence True. `python -m backend.app.ai.provider_check --stage llm`: PASS. Both requested and returned model openai/gpt-oss-120b. First request auto tool choice: finish_reason tool_calls, 0.495 s, 152 prompt + 28 completion = 180 tokens (8 reasoning tokens reported); expected get_test_marker with empty arguments passed. Second request tool_choice none: finish_reason stop, 0.235 s, 180 prompt + 21 completion = 201 tokens; marker roundtrip passed. Sum of two request latencies 0.730 s, 381 total tokens (332 prompt, 49 completion). Script supplies fixed harmless marker, not a real telemetry tool. Raw API smoke, not LangGraph integration, full application latency, held-out accuracy or scientific results. No independent rerun; account quota, billing and repeatability not verified.

Both provider acceptance gates passed; next dataset and hardware pathway audit. Formal evaluation not started.

## Historical original design (superseded; do not execute old setup)

- Primary LLM: openai/gpt-oss-120b, NVIDIA-hosted NIM chat completions.
- Fallback: openai/gpt-oss-20b, only if primary access/capability/latency fails; verify again and
  freeze one model before formal A/B/C comparisons. Never silently swap during experiments.
- Primary embeddings: nvidia/llama-3.2-nv-embedqa-1b-v2, 2048 dimensions; hosted NVIDIA embeddings.
- One provider credential: NVIDIA_API_KEY; base https://integrate.api.nvidia.com/v1.
- No payments authorized. Free developer prototyping access is documented, but account-specific
  quotas, rate limits, model availability and trial duration are unverified; not unlimited or
  production authorization. Check account terms before calls. Only public guideline text and
  harmless test inputs in the initial check; no private room/occupant data sent.
- No local GPU installation required. Do not assume Codespaces can run 120B locally.

## Evidence and rationale

OpenAI (2025), gpt-oss model card, https://arxiv.org/abs/2508.10925 and
https://openai.com/index/gpt-oss-model-card/ : publisher model card/abstract checked.
Open-weight Apache 2.0 reasoning models with tool use; 120B approximately 117B total and
5.1B active per token; publisher reports tool-use and reasoning benchmarks, not our IAQ task.
20B lower compute fallback. Closed paid models impose potential cost and less weight
transparency; local smaller models require resources and separate validation.
NVIDIA model card and hosted API reference:
https://docs.api.nvidia.com/nim/reference/openai-gpt-oss-120b
https://docs.api.nvidia.com/nim/reference/openai-gpt-oss-120b-infer
(documented tools, tool_choice, reasoning_effort). Actual protocol support pending.
NVIDIA embedding model card:
https://docs.api.nvidia.com/nim/reference/nvidia-llama-3_2-nv-embedqa-1b-v2
https://catalog.ngc.nvidia.com/orgs/nvidia/nemo/models/llama-3_2-1b-embedding-base/
https://docs.nvidia.com/nim/nemo-retriever/text-embedding/1.12.0/support-matrix.html
Vendor reports technical QA and MTEB/BEIR-related retrieval evaluation; not a local benchmark.
Hosted API https://docs.api.nvidia.com/nim/reference/nvidia-llama-3_2-nv-embedqa-1b-v2-infer
requires passage/query modes and advertises 512-token inputs (underlying model supports
longer inputs in some deployments); keep chunks under hosted limit, truncate NONE, normalize
vectors (L2 ranking on normalized vectors equivalent to cosine ranking). Rebuild index after
embedding change; never mix hash and semantic vectors. Smaller 300M NVIDIA alternative may
reduce resource needs but would require another retrieval validation. Local embeddings could
avoid API limits but package/hardware compatibility must be checked separately.
Developer access: https://docs.api.nvidia.com/nim/docs/product and
https://docs.api.nvidia.com/nim/docs/api-quickstart . No account or entitlement verified yet.

## Methodology and gate

Hold LLM model ID/provider/settings constant across A/B/C, corpus and embedding model constant
across B/C, use identical question/data snapshots and deterministic numerical tools. Start
temperature 0, low reasoning effort for smoke; freeze final reasoning effort, token cap,
prompts, tool configuration, corpus hash, vector index, package versions and evaluation time
before held-out runs. Temperature 0 does not guarantee repeatability; record repetitions and
actual returned model, token usage and latency; hosted revision may be opaque.
Vendor metrics justify candidate selection, not superiority in our domain. Independently
label relevant passages for retrieval recall@k, human-review answer/citation accuracy,
abstention and supported coverage. No model ranking or accuracy claim from a smoke check.
Acceptance: both embedding modes produce finite 2048-dimensional vectors; expected guideline
ID appears in top 2 on development query; native auto tool call with allow-listed arguments
and tool-result roundtrip pass. Test uses existing 4 guideline records and a harmless marker.
Four bounded requests normally (index, query, two chat); no retries. No real sensor data.
The adapter uses existing locked httpx and LangChain Embeddings. Chat smoke is raw API,
not proof of LangChain chat binding or full agent orchestration. No network test run yet.
If 401/403 check credential/access, 429 check rate limit, 402 or payment prompt stop.
No paid upgrade or silent fallback. For longer requests/202, inspect official API before retry.

## Historical setup (superseded by migration above)

1. Sign into https://build.nvidia.com/openai/gpt-oss-120b and Get API Key.
2. Add personal Codespaces secret at https://github.com/settings/codespaces named
   NVIDIA_API_KEY, restrict repository access to Hansith04/indoor-environmental-ai.
   Restart existing Codespace (stop and reopen). Never paste key in chat or commit it.
   See https://docs.github.com/en/codespaces/managing-your-codespaces/managing-your-account-specific-secrets-for-github-codespaces .
3. In repository root, after checking clean git status:
   git pull --ff-only origin main
   source .venv/bin/activate
   python -m pip check
   python -m pytest -q backend/tests
   python -m backend.app.ai.provider_check
4. Share safe output only; no secret or account details. API access and smoke pass must
   be recorded before Phase 3A. No additional dependencies intended.

## Other blockers

User states supervisor approval is available; recorded as user-confirmed, not independent
written approval or verification of results. MLflow requirement remains unresolved.
Candidate primary replay dataset: University of Urbino et al. (2025),
Multi-Parameter High Frequency Indoor Microclimate Data from University Classrooms,
https://doi.org/10.5281/zenodo.17487080, v1.0, CC BY 4.0; repository metadata checked,
three classrooms, ten-minute records, CO2, temperature, RH, PM and noise. Exact PM channels,
units, timestamp timezone, cadence/missingness and sensor metadata still require CSV audit.
Alternative Kakoulli et al. (2026), https://doi.org/10.5281/zenodo.18385830, three Cyprus
lecture halls, 2/5-minute data; relative light percent is not lux, PM10 availability unverified;
primary record fetch rate limited. Do not invent or merge incompatible measurements.
A candidate is not an audited dataset; choose final replay source only after file inspection,
license confirmation, checksums, timestamp and unit mapping. Never describe as Sri Lankan live data.
Physical sensor inventory and functioning require user/local checks; no power on damaged PMS7003
connector before wiring check. CO2 sensor unavailable; no purchase necessary for masked-data pilot.
Noise scope, MLflow and supervisor verification of actual results remain explicit.

## Follow-up verification

See PRE_PHASE3_VERIFICATION.md for verified publisher file checksums, local audit command and hardware gate. No authenticated provider results supplied yet. No CSV bytes accessed in assistant environment.

Phase 3B.1 reuses the selected provider IDs, 2048 dimensions, low reasoning, temperature 0 and bounded native function proposals. Integrated runtime and actual cost/quota remain unverified. See PHASE3B_AGENT.md; mock gate first.

2026-12-01 public access recheck: Groq https://console.groq.com/docs/rate-limits lists 30 RPM, 1000 RPD, 8000 TPM, 200000 TPD for GPT-OSS-120B free plan; organization-specific limits may differ. https://console.groq.com/docs/billing-faqs distinguishes Free and pay-as-you-go Developer tiers. NVIDIA https://build.nvidia.com/nvidia/nemotron-3_5-embed-1b lists Free Endpoint; https://docs.api.nvidia.com/nim/docs/run-anywhere documents free developer prototype access. Account quotas and billing remain unverified. No hosted call made. No provider change.
