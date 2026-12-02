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

## 2026-12-02 — Step 9.1 resumption (pending, not a result)

Step 9.1.1: reopen existing Codespace, check branch and clean working tree with `git status`; if clean on main, run `git pull --ff-only origin main` and `git log -1 --oneline`. Activate `source .venv/bin/activate`. Stop if the branch is dirty/diverged or the existing environment is missing.

Step 9.1.2: run the immediate read-only local readiness check above. Accept only after actual transcript review: pip check clean, three source CSVs, existing processed audit/profile artifacts and original full.sqlite, reduced.sqlite and manifest.json present, and clean tracked status. File presence is not a checksum or runtime acceptance; a later read-only hash check can confirm original snapshots. Do not output raw observations, candidate timestamps/values or held-out labels. No importer, dependency installation, hosted calls, or held-out tests. Next design step is aggregate-only per-metric feasibility review. Protocol and sample design remain unfrozen.

## 2026-12-02 — Step 9.1 readiness acceptance

User Codespaces transcript on 2026-12-02: clean main before fast-forward 786e74b to 467bc9b, HEAD 467bc9b on main/origin/main/origin/HEAD. Active existing .venv; Python 3.14.2; pip check no broken requirements. Raw CSVs present (Olivetti 4.6M, Turing 4.4M, Von Neumann 4.5M); quality audit 4.8K and window profile 35K; full.sqlite 76K, reduced.sqlite 40K, manifest.json 2.3K. Final git status --short empty. Step 9.1.1–9.1.2 PASS for readiness/file presence only, not fresh hash, regression, calibration or experimental acceptance. No hosted calls or replay regeneration reported. No independent Codespaces shell access.

## Step 9.2 — Integrity and aggregate feasibility (pending)

### Step 9.2.1 — Verify original bytes (read-only)

```bash
sha256sum -c <<'EOF'
7fa8aeb35e36da38b4591178510c856cdfacc05f913fb240c91d92903ff74e23  data/raw/urbino/olivetti.csv
db703db04b098301ecd9455f2ebffcda1b79f4c9aff1bafe01d52d5bec5fe430  data/raw/urbino/turing.csv
452dd54f190c61fceeb6e347314acdaac72ddf9df4fbce48dcd17cb977733a3c  data/raw/urbino/von_neumann.csv
7ab634775dd08fa64938ecb966f0e7536d0ac64e5f82cbbc2017bd10b2fb0985  data/replay/urbino-v1-development-01/full.sqlite
9253d85e78c667ae7bc6c6263b8e9dee7866eff97c343c715c21026c1162bf8c  data/replay/urbino-v1-development-01/reduced.sqlite
EOF
```

All five must report OK. Stop on any mismatch; do not regenerate files.

### Step 9.2.2 — Aggregate-only feasibility

Only after all hashes pass, read the existing profiler artifact, not raw candidate records:

```bash
python - <<'PY'
import hashlib
import json
from pathlib import Path

p = json.loads(Path("data/processed/urbino_window_profile.json").read_text())
assert p["doi"] == "10.5281/zenodo.17487080"
assert p["cadence_seconds"] == 300
assert p["window_keys_are_minutes"] is True
assert sorted(f["file"] for f in p["files"]) == [
    "olivetti.csv", "turing.csv", "von_neumann.csv"
]
rows = []
for f in p["files"]:
    raw = Path("data/raw/urbino") / f["file"]
    assert hashlib.sha256(raw.read_bytes()).hexdigest() == f["sha256"]
    profiles = {
        "timestamp_only": f["timestamp_only"],
        "all_five": f["all_five_screened"],
        **f["per_metric_screened"],
    }
    for metric, s in profiles.items():
        w = s["windows"]
        rows.append((
            raw.stem, metric, s["eligible_slots"],
            s["longest_consecutive_slots"],
            *(w[k]["nonoverlapping_count"] for k in ("60", "480", "1440")),
            *(w[k]["rolling_count"] for k in ("60", "480", "1440")),
        ))
print("Profiler source hashes match: PASS")
print("room metric eligible longest_slots 1h_disjoint 8h_disjoint 24h_disjoint 1h_rolling 8h_rolling 24h_rolling")
for row in rows:
    print(*row)
PY
git status --short
```

Expected: source hash linkage PASS, 21 aggregate rows (three rooms times seven profiles), no candidate timestamps or observation values, clean Git status. Counts span the original source year including development day, not held-out-only counts; rolling windows overlap, and disjoint windows need not be statistically independent. Artifact linkage is not a fresh independent recomputation or proof of calibration. Use these counts to assess feasible question types; predeclare selection excluding January 1, 2024 before candidate selection. No protocol freeze, held-out execution, importer or provider calls. Send only safe terminal output.
