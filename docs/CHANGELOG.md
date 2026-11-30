# Changelog

## 2026-11-30 — Phase 0

- Established repository-first development workflow.
- Defined proposed Agentic RAG research direction.
- Documented incomplete sensor availability.
- Created proposed system architecture.
- Drafted comparative experimental methodology.
- Created permanent research and agent instructions.
- Initialized scientific review and living handoff.
- Created development directory placeholders.

No application functionality or experimental performance
has been verified.

## 2026-11-30 — Bootstrap verification

- Verified successful scaffold creation in Codespaces.
- Verified Bash and multiline command execution.
- Confirmed all 30 initial files staged.
- Initial remote commit remains pending.

## 2026-11-30 — Phase 0 completed and GitHub access restored

- Initial scaffold commit c2a3547 and remote synchronization confirmed by Codespaces output.
- Private repository metadata, read and push permissions verified; handoff, changelog and agent instructions retrieved.
- Handoff updated for Phase 1 (scientific foundation and minimal AI environment setup).
- No application code or experimental performance verified.

## 2026-11-30 — Phase 1 initial foundation and environment

- Read all Phase 0 reference documents and inspected remote main; base commit 2e1e9dbb2a227c281de6ea51d9db9c6438feb313.
- Verified targeted literature and official guideline values; refined provisional research gap.
- Added source-labelled seed corpus, LangChain/Chroma retrieval, conditional LangGraph CLI,
  optional explicitly enabled OpenAI generation adapter, and four infrastructure tests.
- Added dependency ranges, environment setup, acceptance gate and scientific review.
- Updated architecture, plan, README, handoff and continuation prompt.
- Runtime tests and provider/model selection pending; no experimental results.

## 2026-11-30 — Phase 1 runtime verification

- Recorded user-provided Codespaces transcript: pip check clean; 4 tests passed, 18 warnings in 1.32s; Python 3.14 inferred from paths.
- Guideline CLI retrieved SL2022-T2-PM25 and WHO2021-PM25 in evidence-only mode; no LLM answer or room observations.
- Runtime smoke gate passed; exact Python version and reviewed dependency freeze pending. No scientific performance claims.

## 2026-11-30 — Phase 1 exact environment versions

- User transcript confirms Python 3.14.2; langchain-core 1.8.5; langgraph 1.2.24; langchain-chroma 1.2.0; langchain-openai 1.8.5; chromadb 1.5.9.
- Local pip freeze generated; grep screening returned no matches for direct URLs, editable or file references. Lock commit and remote verification pending.
- Retain working Python environment; no new model or sensor results.

## 2026-11-30 — Phase 1 closure / Phase 2 initial telemetry

- Verified remote lock commit b204845a595354ad1ec5dd6d42b58c8213eb6e66 with 109 pinned package entries; fresh reconstruction untested.
- Added provenance-aware SQLite observation contract, validated ingestion and bounded read-only latest/window tools, plus 16 synthetic test cases.
- Local Python 3.13.5: 16 passed in 0.10s. Codespaces full regression pending; no scientific performance or real sensor data.

## 2026-11-30 — Deadline extension and planning

- User reports revised thesis deadline of 15 December 2026; exact cutoff not supplied.
- Updated research schedule, handoff and continuation prompt; internal completion target 14 December.
- User reports running Phase 2 regression commands, but outputs are pending. No new verified software or research results.

## 2026-11-30 — Phase 2 closure

- User Codespaces transcript confirms code commit f03c69e7d9c789c32f2efb8d8714d416bf3c490c, clean dependency check and full regression: 20 passed, 18 warnings in 2.25s.
- Phase 2 software acceptance gate passed. Phase 3 controlled Agentic RAG integration next. No new sensor or scientific model results.

## 2026-11-30 — Pre-Phase 3 model selection

- Selected NVIDIA hosted GPT-OSS-120B and NV-EmbedQA 1B v2, documented alternatives and conditional access gate.
- Added provider smoke script (auth, semantic retrieval, native tool call and roundtrip); not executed. No paid requests or new dependencies.
- Recorded user-reported supervisor approval, primary candidate dataset metadata and outstanding audits. No new research results.

## 2026-11-30 — Pre-Phase 3 verification preparation

- Rechecked official Urbino dataset metadata and original MD5 values; CSV access failed in assistant environment. Added original-byte audit script and local verification guide; script unexecuted.
- Recorded earlier documented hardware models, unresolved physical checks and provider credential boundary. No new experimental data or API calls.

## 2026-11-30 — Hosted endpoint migration

- User reported HTTP 410 at original embedding-first provider check; catalog confirms deprecated free endpoints. Revised to Groq GPT-OSS-120B and NVIDIA Nemotron 3.5 Embed 1B; added independent stage checks, distinct credentials and updated setup. No successful authenticated request or research result yet.

## 2026-11-30 — Environment troubleshooting

- User verified sync to 84e40cd. Embedding check failed before API request at langchain_core import; virtual environment appears inactive. Reactivate existing environment and retry; no new model or scientific results.

## 2026-11-30 — NVIDIA embedding gate passed

- User-provided Codespaces transcript (2026-11-30): active .venv, Python 3.14.2, executable /workspaces/indoor-environmental-ai/.venv/bin/python, pip check clean, langchain-core 1.8.5, NVIDIA key presence True. `python -m backend.app.ai.provider_check --stage embeddings` passed passage/query calls, 2048-dimensional semantic retrieval with nvidia/nemotron-3.5-embed-1b; ranked IDs SL2022-T2-PM25, SL2022-T2-PM10. Expected ID rank 1, top-two gate PASS. No independent rerun; local HEAD not supplied with this transcript. One development query, four-record corpus, not held-out accuracy or full agent validation. Account quota/cost not established.
- Next: independent Groq LLM gate. Documentation only; no code/dependency changes.

## 2026-11-30 — Groq LLM gate passed

- User Codespaces transcript (2026-11-30) confirms clean tree before fast-forward from 4d1c473 to 91e645b, active .venv, GROQ_API_KEY presence True. `python -m backend.app.ai.provider_check --stage llm`: PASS. Both requested and returned model openai/gpt-oss-120b. First request auto tool choice: finish_reason tool_calls, 0.495 s, 152 prompt + 28 completion = 180 tokens (8 reasoning tokens reported); expected get_test_marker with empty arguments passed. Second request tool_choice none: finish_reason stop, 0.235 s, 180 prompt + 21 completion = 201 tokens; marker roundtrip passed. Sum of two request latencies 0.730 s, 381 total tokens (332 prompt, 49 completion). Script supplies fixed harmless marker, not a real telemetry tool. Raw API smoke, not LangGraph integration, full application latency, held-out accuracy or scientific results. No independent rerun; account quota, billing and repeatability not verified.
- Both provider gates passed; next dataset audit. Documentation only.

## 2026-11-30 — Urbino preliminary audit and author notebook review

- User Codespaces transcript (2026-11-30): all three original CSV downloads completed; raw directory ignored; preliminary audit passed all publisher MD5 checks, 269115 rows total (Olivetti 91178, Turing 87826, Von Neumann 90111), zero malformed rows and zero lexical missing tokens, six finite numeric channels per row. Columns timestamp, co2, humidity, noise, pm10, pm2.5, temperature. First/last records 2024-01-01T00:05:00Z and 2025-01-01T00:00:00Z in all files; full timestamp audit pending. SHA256: olivetti 7fa8aeb35e36da38b4591178510c856cdfacc05f913fb240c91d92903ff74e23; turing db703db04b098301ecd9455f2ebffcda1b79f4c9aff1bafe01d52d5bec5fe430; von_neumann 452dd54f190c61fceeb6e347314acdaac72ddf9df4fbce48dcd17cb977733a3c. No illuminance. Local HEAD not supplied; assistant did not access CSV bytes.
- Publisher Zenodo https://zenodo.org/records/17487080 states ten-minute cadence, but linked author notebooks at https://github.com/IoTUniurb/classroom_dataset_scripts/tree/455d30bcf824c3c03cf813a35a59d4822c8b088a reference 5m InfluxDB exports, pivot by timestamp, clip CO2 5000, RH 90, both PM 1000 and temperature 50, and their saved outputs match row counts and extrema in user audit. process.ipynb labels CO2 ppm, temperature degC, RH %, PM ug/m3, noise RMS dBFS. Units documented; calibration and aggregation semantics unverified. Noise label is not dBA; recommend exclude from quantitative replay pending scope confirmation. No interpolation; authors interpolate hourly plots but do not use those as evidence. Turing CO2 reaches 5000, Olivetti PM10 reaches 1000; flag equality to documented caps, not proof all such values are clipped. 2024 leap year gives 105408 five-minute or 52704 ten-minute interval-ending slots; actual cadence/gaps/duplicates remain unknown.
- Added second-stage quality audit script; execution pending. No raw files committed.
