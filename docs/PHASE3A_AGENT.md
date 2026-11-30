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
