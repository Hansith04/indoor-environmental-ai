# Phase 4 — Controlled comparative evaluation preparation (proposed)

Phase 3B.2 closed for the five scoped hosted development cases only. See PHASE3B_AGENT.md.
No held-out scientific runs, final rubric freeze, baseline implementation or results yet.

## Phase 4A — Evaluation design and software prerequisites

1. Keep Phase 3A/3B and frozen development snapshots unchanged as regression controls.
2. Review existing window profiler aggregate per-metric feasibility and source quality.
   Joint five-channel window shortages do not establish every per-metric shortage.
   Exclude January 1 2024 development dates from held-out selection. Predeclare
   deterministic selection, seed if used, sample eligibility, actual gaps vs truncated
   slices, quality screening and nonoverlap. Separate full/reduced stores; never expose
   withheld values or gold answers to evaluated systems. Do not weaken complete-window
   policy to manufacture assessment cases.
3. Existing binding is hardcoded to three development slices. Build a separate
   trusted evaluation manifest/binding and runner, with hash verification, bounded
   read-only tools, provenance and mask checks. No arbitrary agent DB access.
4. Implement and test comparable A (same LLM/tools without guideline retrieval),
   B (same LLM/tools plus basic semantic RAG), and C (bounded orchestration plus
   deterministic gates), per LITERATURE_AND_PROTOCOL.md. Freeze prompts and answer
   formats, model IDs, settings, corpus hash and snapshots before held-out execution.
   C currently only accepts exact canonical statements and always abstains on assessment;
   this is not general generation or entailment checking. A/B are not yet implemented.
   If generation constraints differ, the comparison measures a combined intervention,
   not the isolated effect of retrieval or orchestration; explicitly account for this.
   Do not count every assessment abstention as a success: separate answerable and
   unanswerable cases, and report supported coverage. Restrict claims to structured
   requests and the four-record guideline corpus unless expanded and verified.
5. Define held-out question mix, independently reviewed gold answers and scoring
   rules before model outputs. Initial target 30 questions (six per category per
   protocol); final feasible design, paired run count, rate/token budget and repetitions
   must be specified before freeze, not assumed. Natural gaps and intentionally
   masked cases must be labeled separately. No positive regulatory verdict without
   validated applicability and averaging semantics. Do not mislabel software gates
   or development samples as scientific evaluation. Include failures and denominators.
6. Record end-to-end wall time separately from summed provider request latency;
   record actual attempts, token usage and costs where verified. Free accounts only;
   stop on quota/payment uncertainty. No silent model substitution or retries.
   Supervisor must verify actual results; clarify course MLflow requirement and
   noise scope. Do not invent a forecasting model or calibration.

## Immediate read-only local readiness check

In existing Codespaces, after clean status and fast-forward, activate existing venv:
~~~bash
python -m pip check
ls -lh data/raw/urbino
ls -lh data/processed
ls -lh data/replay/urbino-v1-development-01
git status --short
~~~
Send output only; do not upload raw observations or held-out labels.
Use existing profiler aggregate output in the next design step, without inspecting
candidate measurements in the assistant conversation. No hosted requests in this check.
No replay importer rerun. Phase 4A implementation and protocol freeze are pending.

## Parallel work

Physical ESP32/DHT22/BH1750 model/pin verification and staged local sensing still
pending. Do not power damaged PMS7003; unavailable pollutant and noise sensors remain
unavailable/unconfirmed. Deadline reported as 15 December 2026; supervisor and exact
cutoff confirmation pending. Dashboard/alerts and thesis evidence remain required.
