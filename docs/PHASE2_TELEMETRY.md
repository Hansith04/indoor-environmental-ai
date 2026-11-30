# Phase 2 — Telemetry and analytical evidence tools

## Scope and scientific rationale

Use separate relational evidence storage, not vector similarity for numerical analysis.
EPA Quality Assurance for Air Sensors (https://www.epa.gov/air-sensor-toolbox/quality-assurance-air-sensors)
and Enhanced Air Sensor Guidebook (2022, https://nepis.epa.gov/Exe/ZyPURL.cgi?Dockey=P1017AWL.TXT)
discuss completeness relative to expected data, time conventions and quality checks. These
inform the design, not an indoor compliance standard. Phase 1 SL/WHO guideline windows remain
separate. Python sqlite3 official reference: https://docs.python.org/3.14/library/sqlite3.html
(read-only URI and bound parameters). No new external dependencies.

## Implemented contract

- Stream = room, device, source, provenance kind, run. Select exact stream in trusted application;
  do not let LLM select arbitrary DB path or SQL. Separate live/replay/synthetic/estimated/external.
- Metric/unit pairs: temperature/degC, humidity/%RH, illuminance/lux, co2/ppm, pm25/ug/m3,
  pm10/ug/m3. Pollutants supported by schema only; no claim of sensors. Noise deferred.
- UTC observation and ingestion timestamps (timezone required); preserve original instant for replay.
  Explicit quality status and null missing values; no zero substitution. Finite numbers and basic
  physical bounds are checked, not sensor calibration. Trusted ingestion must use the validator;
  no authenticated ingestion endpoint yet. A unique stream/metric/timestamp key rejects duplicates
  and rolls back batch. No raw data committed.
- latest(metric, as_of, max_age_seconds): only returns usable value for newest valid non-stale row;
  returns null for missing, suspect, invalid or stale. No silent fallback to older measurements.
  Default 300 s is a configurable prototype freshness policy, NOT a scientific safety threshold.
- window(metric, start, end, cadence_seconds): strict interval-ending timestamp grid (start,end],
  <=24h and <=1440 expected samples. Requires exactly one valid sample per slot, no extra/off-grid
  rows. Returns count, coverage and evidence IDs; withholds mean/min/max if incomplete. Arithmetic
  mean only, not regulatory comparison or integrated exposure. Exact grid and 100% coverage are
  conservative pilot choices; real jitter handling and dataset-specific cadence must be validated.
  Very dense off-grid data is capped at 1441 rows, so reported valid_count/coverage can be a lower
  bound for over-limit invalid windows; never releases a mean in that case.
- Fixed snapshot ingestion cutoff; for live also respect as_of ingestion cutoff, preventing
  lookahead. Replay can be ingested after original observation time, provided it precedes the
  trusted snapshot cutoff. Freeze DB snapshot for experiments (timestamp cutoff alone cannot
  guarantee immutability). Evidence IDs are local to a database; attach dataset/snapshot hash later.
- No semantic retrieval or generated answer changed here. These Python methods are bounded
  evidence tools ready to be wrapped in LangChain/LangGraph in Phase 3; not yet LLM tool calls.
  Estimated/external evidence must never be used as indoor measured ground truth. The application
  must restrict which stream is eligible for a particular question.

## Verification

Assistant local isolated Python 3.13.5 run (2026-11-30):
python -m pytest -q backend/tests/test_telemetry.py
Result: 16 passed in 0.10s. Only synthetic temporary databases; one simulated live-kind
case explicitly tests time cutoffs, not actual hardware. Code blob 5de582d0a37431796e08e10935984b09adb9cf84,
test blob 813d985efec2f7fad90f33b62266b87ca1ca71e8. Verify remote blob identity.
No scientific performance results. Phase 1 tests not rerun locally.

Codespaces acceptance gate (active existing .venv, clean tree):
```bash
git status
git pull --ff-only origin main
python -m pip check
python -m pytest -q backend/tests
```
Expected: 20 tests total (4 prior + 16 new), not an observed Codespaces result.
Report actual output. Next: controlled LangGraph orchestration connecting retrieved guideline
evidence and bound telemetry tools, evidence sufficiency/abstention and real provider selection.
No paid API calls, hardware wiring or UI work in this checkpoint.

## Codespaces acceptance record — 2026-11-30

User transcript at f03c69e7d9c789c32f2efb8d8714d416bf3c490c: `No broken requirements found.`; `20 passed, 18 warnings in 2.25s`. Warnings are the previously observed LangSmith/Chroma asyncio deprecations. Phase 2 acceptance gate passed; real sensor ingestion, model generation and scientific performance remain unverified.
