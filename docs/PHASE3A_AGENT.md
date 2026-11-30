# Phase 3A — Offline bounded Agentic RAG integration

Base checkpoint 3bc5fb8. No model or dependency changes; no hosted requests.

## Design and limits

Trusted application input fixes condition, room, metric, intent, reference time and
allowed averaging window. The planner is injected and can order only the exact
required tools; arbitrary SQL, file paths, extra arguments, room switching, missing
required calls and duplicate calls are rejected. LangGraph routes the bounded
plan through latest/window/guidelines nodes and a deterministic evidence gate.
The initial planner is deterministic, not LLM-driven. This deliberately narrow
structured interface does not yet interpret unrestricted natural-language questions.
The optional injected evidence selector cannot add claims; no free-text model
generation is enabled. Evidence output is structured, answer and llm_model null.
The existing Chroma seed retriever uses token hashing for offline smoke only.
Guideline retrieval must match trusted corpus text and metadata, metric, authority
and averaging period. This is not a full semantic or factual entailment check.
Assessment always abstains: actual regulatory applicability and averaging
semantics are not established. A one-hour descriptive sample mean is not an
eight- or twenty-four-hour guideline comparison. Outside the chosen slice is
reported distinctly, not as a natural source gap.

The binding pins the reported exact snapshot timestamp, run, case, source and
database SHA256; only the chosen database is read. Reduced replay never queries
the full DB or raw CSV through the tool interface. This is application-level
binding, not process-level isolation or protection against trusted filesystem
mutation between verification and use. Evidence IDs include the database hash.
No held-out case or gold values are used. Official LangGraph Graph API reference
already recorded in PHASE1_SETUP.md; reused StateGraph API and Phase 2 tools.

## Acceptance in the existing Codespace

Do not recreate the existing replay snapshot. From repository root, clean main
and active existing .venv:

```bash
git status
git pull --ff-only origin main
git log -1 --oneline
source .venv/bin/activate
python -m pip check
python -m pytest -q backend/tests
python scripts/check_phase3a_replay.py
```

The integration script checks all three classrooms, both conditions, full/reduced
shared temperature/RH summaries, withheld pollutants, bounded latest/window
evidence, 24h abstention and matching guideline retrieval. It reads only the
existing selected snapshot files, does not regenerate or modify them, and prints
a summary without raw values. Synthetic unit tests and actual replay checks are
distinct software gates, not scientific performance results. Send terminal output.
Do not advance to hosted generation until these pass. No paid calls authorized.

Optional CLI inspection:

```bash
python -m backend.app.ai.phase3a --condition full --room turing --intent assessment --metric pm25 --hours 24
python -m backend.app.ai.phase3a --condition reduced --room turing --intent latest --metric co2
```

## Verification status

Authored in this session. Assistant environment cannot resolve GitHub via git,
has no LangGraph/Chroma dependencies or private Codespaces replay files and no
Codespaces shell. Runtime checks pending in the existing Codespace. No model
accuracy, sensor measurements, hosted generation, or actual replay results claimed.

## Codespaces acceptance record — 2026-11-30

User Codespaces transcript (2026-11-30) confirms clean tree before fast-forward a3ec75b to 40fab2f, HEAD 40fab2f on main/origin/main, active .venv. `python -m pip check`: No broken requirements found. `python -m pytest -q backend/tests`: 34 passed, 18 warnings in 1.72s (4 Phase 1, 16 Phase 2, 14 Phase 3A). Warnings are 17 LangSmith and 1 Chroma asyncio.iscoroutinefunction deprecations, nonfatal. `python scripts/check_phase3a_replay.py`: PASS, 66 graph invocations, Olivetti/Turing/Von Neumann, full/reduced, scientific_evaluation false, hosted_requests 0. Existing pinned replay hashes verified by binding on each invocation. User transcript only; no independent Codespaces rerun. Software gate PASS, not scientific model accuracy, inference latency, process-level isolation, physical sensing or hosted semantic/LLM integration.

Phase 3A closed for the stated offline software scope. Next: Phase 3B: implement and test the selected NVIDIA Nemotron 3.5 Embed 1B semantic retriever and Groq GPT-OSS-120B bounded tool-selection adapter inside the existing graph. Retain trusted request/condition/room/time and exact tool requirements; reject malformed or extra calls, prevent withheld-data leakage, and keep deterministic abstention authoritative. Start with offline mocked provider responses and adversarial tests, then explicit bounded free-tier development smoke calls in Codespaces; no paid services, no held-out evaluation until protocol freeze. Record actual returned model, usage, latency, evidence and failures. Preserve frozen replay, no private local telemetry sent. Hardware, MLflow/noise clarification and supervisor result verification remain pending.
