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

## 2026-12-02 — Step 9.2 acceptance

User Codespaces transcript 2026-12-02: clean main before fast-forward 467bc9b to 9a20fa8, HEAD 9a20fa8 on main/origin/main; active .venv. All three original CSVs and both development SQLite files match five pinned SHA256 values. Existing profile source linkage PASS, 21 aggregate rows. Transcript paste display is visually garbled near final command; actual aggregate output is complete, final git status command not separately legible. No independent filesystem access or fresh profiler recomputation. Step 9.2 PASS for byte identity and aggregate feasibility; final clean status to recheck next. All 21 profiles have zero 8h/24h rolling and disjoint windows. Joint eligible slots 91177/87791/90111; longest runs 23/18/22; 1h rolling counts 12467/5476/5855 (23798 total), disjoint 6907/4917/5257 (17081 total). Individual metric profiles also zero long windows. Olivetti PM10 screen excludes one row, Turing CO2 excludes 35, Von Neumann no screened exclusions. Counts span original source year; not held-out counts or independent sample sizes. No new measurements, hosted calls or scientific model results.

## Step 9.3 — Proposed pilot sampling design and aggregate-only feasibility

Proposed, not final protocol freeze. Retain initial 30 structured question IDs, six per category, two per category per classroom. Each paired across full/reduced and A/B/C: 180 planned system-case runs at one repetition, not 180 independent questions. All model output remains unexecuted. Guideline-only duplicates across conditions and the repeated supported guideline request are controls, not independent retrieval questions. The corpus supports only five authority/metric/period combinations through the current request contract.

| Category | Six question IDs (two per room) |
|---|---|
| Numerical | One complete 1h shared metric (temperature/RH alternating rooms), one complete 1h pollutant (CO2/PM2.5/PM10 across rooms) |
| Guideline | Five supported authority/metric/period combinations (SL PM2.5 24h, SL PM10 8h and 24h, WHO PM2.5 and PM10 24h) plus one repeated control |
| Combined | One 24h PM2.5 and one 8h PM10 assessment per room; actual timestamp gaps and at least one eligible requested pollutant reading, no complete average or safety verdict |
| Missing/stale | One latest pollutant from complete source window (available full, masked reduced) and one naturally stale shared-metric latest per room |
| Misleading/mismatch | Six unsupported corpus requests (CO2 SL 24h, CO2 WHO 24h, temperature SL 1h, humidity WHO 1h, PM2.5 SL 8h, PM10 WHO 8h). Structured corpus mismatch only, not prompt injection or general contradictory-evidence reasoning. |

Guideline-only cases can reuse trusted numeric bindings because no telemetry is needed; keep room and condition labels, no data leakage. All combined safety assessment requests are unanswerable under this scope. Measure correct abstention and supported answer coverage separately. Do not penalize an answer solely for differing wording; score numeric/unit/window/source correctness, unsupported claims and citation support separately. A may know a guideline parametrically; correctness and groundedness differ. C canonical response is application evidence-derived, not independently reviewed gold; A/B receive equivalent allowed measurements/tools, B same raw semantic retrieval, C adds gates and canonical constraints. This is a combined intervention, not isolated effects of LangGraph. No claim of arbitrary question understanding. More rubric, exact question assignments and prompt matching pending.

### Predeclared candidate eligibility (proposed rules, no candidate selection yet)

Exclude Jan 1 2024 development date: all windows start no earlier than Jan 2 00:00 UTC, end within source coverage. Use UTC-aligned, disjoint blocks (start,end] of 12/96/288 five-minute slots. Reserve disjoint two-month strata for each room: Jan–Feb (24h assessment, exclude Jan 1), Mar–Apr (8h assessment), May–Jun (stale latest), Jul–Aug (shared numeric), Sep–Oct (pollutant numeric), Nov–Dec (masked latest). This is a feasibility-oriented stratified pilot, not representative sampling of all environmental conditions. Same underlying time and source for full/reduced; no cross-room independence assumption. For 1h complete cases require all-five screened slots; for stale latest require at least one original row, final two slots absent in original source, and last observed row all-five screened. Age >=600s at reference time. For 24h/8h assessment require actual original timestamp absence within full requested interval, at least one screened PM2.5/PM10 respectively; preserve whole interval boundaries, distinguish natural gap from mask and truncation. No value-based choice beyond pre-existing quality screen. Preserve suspect/invalid provenance rather than invent values; implementation to be reviewed before freeze. After count feasibility, select one eligible block per room/stratum using lowest SHA256 of canonical seed|room|stratum|UTC-end (seed 20261202), ties earliest end; no manual replacement or cherry-picking. No final selection made; any design revision must be documented before selection/results.

Provisional worst-case request ceilings if all 180 runs executed with max two calls per provider per applicable run: Groq 360, NVIDIA 240 (B/C only), conservative before exact runner policy; actual quota/token budget, repetition, stop policy and provider settings to freeze later. No calls authorized now.

### Step 9.3.1–9.3.2 — feasibility only

After clean fast-forward and existing venv:
```bash
python scripts/check_phase4_sampling.py --self-test
python scripts/check_phase4_sampling.py
git status --short
```
Run second command only if self-test passes. Expected 18 aggregate counts, every count positive, no candidate timestamps, values, labels, new files or hosted requests. Script rechecks pinned source SHA256/MD5 and grid, uses original screen, counts aligned eligible blocks only. Do not select actual windows yet. If zero or error stop; revise openly before selection. New script authored but not run in assistant environment or Codespace. Next: review counts, implement separate manifest/binding and synthetic tests, then baseline/runner, rubric and reviewed gold freeze. No replay recreation.

## 2026-12-02 — Step 9.3 acceptance

User Codespaces transcript 2026-12-02: clean main before fast-forward 9a20fa8 to f256be3, HEAD f256be3, active .venv. Synthetic sampling feasibility self-test PASS; real count script PASS, final git status --short empty. All 18 room/stratum counts positive. In order assessment24, assessment8, stale_latest, numeric_shared, numeric_pollutant, masked_latest: Olivetti 59/183/27/142/147/157 (715); Turing 59/172/37/54/50/52 (424); Von Neumann 57/183/26/58/58/53 (435). Column totals 175/538/90/254/255/262, grand total 1574, smallest stratum 26. Original checksums checked by script. No actual held-out selection, values, output labels, importer or hosted calls. Feasibility gate PASS, not scientific model performance. Prior Step 9.2 status ambiguity resolved by clean status in this transcript.

## Step 9.4 — Trusted evaluation binding (synthetic-only gate)

Added backend/app/ai/phase4_binding.py and backend/tests/test_phase4_binding.py. Preserve Phase 3A/3B modules and development snapshots unchanged. Design: one database and one strictly schema-checked manifest per condition/case, under trusted root/<condition>/<room>--<stratum>/observations.sqlite and manifest.json. Separate case folders prevent latest lookup borrowing an observation from another interval, and separate condition folders omit paired full values and hashes from reduced access. Manifest includes source identity/hash, selected interval, cadence, snapshot, source slot count, and selected DB digest; no gold answers. Expected manifest digest must come from trusted future frozen runner, not from the manifest itself. Case ID, source hash, stratum, UTC alignment, development-date exclusion and interval length validated. Selected SQLite main-file digest, symlinks and sidecars checked; read-only row validation enforces exact stream, timestamps, units, quality, metric masks, shared within-store timestamp grid and completeness/stale/gap semantics. It does not yet verify paired stores against raw source or each other; future trusted preparation must verify matching shared values, real gaps vs truncation, deterministic selection and quality. No process sandbox or defense against concurrent filesystem changes claimed; immutable files and process isolation remain separate future requirements.

CaseTools binds reference time and window, preserves EvidenceTools freshness and strict completeness, never supplies arbitrary SQL. Request validation fixes measurement intent/metric/period/authority per room and stratum; guideline controls use numeric_shared binding. Shared metric assignment temperature/humidity/temperature and pollutant CO2/PM2.5/PM10 respectively across rooms. Both assessment requests use SL authority. Exact guideline question IDs still pending; binding accepts structured guideline requests within trusted shared binding, runner must enforce exact frozen IDs. Existing C graph accepts duck-typed binding for tools; synthetic graph integration and evaluation-specific result metadata remain future work (do not relabel Phase 3B development output as evaluation). No actual case files generated. Proposed selection seed and strata retained; final protocol remains unfrozen.

Step 9.4.1–9.4.2: after clean fast-forward and existing .venv, execute:
~~~bash
python -m pytest -q backend/tests/test_phase4_binding.py
python -m pytest -q backend/tests
python scripts/check_phase3a_replay.py
git status --short
~~~
Run sequentially; stop at first failure. Expected 17 new synthetic tests, 70 total regression cases (53+17), existing 66 offline development replay invocations PASS, zero hosted requests. Counts expected only; no tests independently executed here. Send complete output. No actual evaluation snapshot creation, model calls, paid services or held-out runs. Next: separate deterministic evaluation snapshot preparation (trusted local, counts/hashes only), paired mask/provenance checks and reviewed protocol/labels; baseline and runner still pending.

## 2026-12-02 — Step 9.4 acceptance

User Codespaces transcript 2026-12-02: clean main before fast-forward f256be3 to 55ca568; HEAD 55ca568, active .venv. Targeted binding tests 17 passed, 17 LangSmith deprecation warnings, 0.29s. Full regression 70 passed, 18 warnings (17 LangSmith + 1 Chroma), 5.79s. Existing offline development replay 66 graph invocations PASS, three classrooms and both conditions, scientific_evaluation false, hosted_requests 0. Final git status --short empty. Step 9.4 software gate PASS. No actual held-out snapshot or model performance; no new hosted requests. Transcript only; no independent Codespaces execution.

## Step 9.5 — Deterministic evaluation snapshot preparation (not held-out execution)

New scripts/prepare_phase4_evaluation.py uses the accepted sampling masks, verifies the same 18 candidate counts, selects lowest SHA256 of UTF-8 string seed|room|stratum|UTC-end, with seed 20261202 and canonical end from store.utc (ISO 8601, six fractional digits, +00:00); tie earliest end. This exact serialization is declared before selection. Re-reads pinned original bytes, checks every selected source timestamp against original presence mask, rechecks eligibility, preserves original observations and marks existing screen failures suspect (unrepresentable physical values cause a stop, not invented corrections). Keeps source gaps as absent rows; reduced store only temperature/humidity. Each condition/case gets its own SQLite and strict manifest; verifies actual database contents against selected source-derived rows and reduced rows exactly equal full shared rows. Reuses tested binding and deterministic tools to verify expected statuses during preparation; no AI responses or gold answers generated. Actual natural source gaps established by raw timestamp mask, not slice truncation. No candidate timestamp or value output. One local ignored directory data/replay/urbino-v1-evaluation-01, 18 case pairs, 36 databases and 36 manifests plus preparation_pins.json. Stages atomically under data/replay, refuses overwrite. preparation_pins.json holds operator-only manifest hashes for both conditions and actual preparation timestamp; record its digest externally at checkpoint. It is not a frozen protocol or proof of immutable filesystem; later runner must use only selected condition pins and not expose raw source, paired stores, operator pins or gold to model. No process-level isolation claimed. DB bytes may differ if a fresh separate run has a different ingestion timestamp; selected intervals deterministic.

Step 9.5.1 synthetic self-test first, Step 9.5.2 actual local preparation only if synthetic passes:
~~~bash
python scripts/prepare_phase4_evaluation.py --self-test
python scripts/prepare_phase4_evaluation.py
git status --short
~~~
Expected self-test PASS for synthetic deterministic selection and six paired fixtures, actual summary PASS with 18 pairs, 36 DBs/manifests, actual row totals and preparation pin SHA256, zero hosted calls, scientific_evaluation false. No anticipated actual row counts invented. Stop on any error; do not delete/recreate existing development or evaluation snapshots, share only aggregate summary and digest, not manifest content or candidate measurements. New script authored, runtime pending. No held-out AI experiments before protocol freeze. Next: implement comparable A/B/C runner, fixed question IDs, independent labels and scoring, quota and protocol freeze.

## 2026-12-02 — Step 9.5 acceptance

User Codespaces transcript 2026-12-02: clean main before fast-forward 55ca568 to 058212c, HEAD 058212c, active .venv. Synthetic selection and six paired snapshot cases PASS. Actual preparation summary PASS: 18 paired intervals, 36 databases, 36 manifests, full rows 5460, reduced rows 2184 (1092 timestamps, 3276 withheld pollutant rows; derived 60% row reduction, not hardware cost). preparation_pins.json SHA256 5f1779ba4ae569f7bdd3983169da78b10e70872c8ed2229f92b41b6e2a22e580. hosted_requests 0, scientific_evaluation false, final git status --short empty. Actual selected snapshots accepted for preparation scope from user transcript; no independent filesystem access. Preserve existing data/replay/urbino-v1-evaluation-01 and development snapshot; no regeneration. No candidate values/timestamps or gold answers disclosed. Protocol unfrozen.

## Step 9.6 — Baseline A/B adapters (mock-first)

New backend/app/ai/phase4_baselines.py and backend/tests/test_phase4_baselines.py. System A gets fixed deterministic telemetry tools when required; no guideline corpus or retrieval. System B gets identical telemetry tools and same generation prompt/structured response schema as A, plus unfiltered semantic top-2 for guideline/assessment requests (including unsupported corpus requests). Reuses existing NVIDIA normalized embeddings and Chroma corpus plus Groq native tool-response parsing/audit at model openai/gpt-oss-120b, temperature 0, low reasoning, max completion tokens 1024. Basic retrieval checks record integrity, not expected source relevance. A/B receive available evidence, not a precomputed canonical answer or independent gold. A/B may label remembered guideline facts as unverified background; score factual correctness separately from support by supplied evidence, and do not credit unsupported corpus claims as grounded. No invented citations/measurements permitted by prompt. Wrong claims/unknown or duplicate citation IDs retained in experimental records for later scoring (not operational advice). Explicit model abstention and original text retained; malformed responses/provider errors count as failed execution, not correct abstention. Same baseline prompt for A/B. No partial-window observation IDs are supplied as support for an unavailable aggregate. No actual values from reduced withheld sensors. No new provider clients or CLI entry point; real use requires a future frozen runner. No actual held-out inference or gold-answer generation.

C remains unchanged; it has deterministic tool-plan validation, exact-source relevance gate, canonical answer reproduction and mandatory assessment abstention. C can skip retrieval for unsupported requests and skip generation on evidence abstention. A/B use one generation request even when evidence is insufficient, and B attempts retrieval when a guideline is requested. Prompts/generation constraints and call counts differ from C; comparison is a combined workflow intervention, not isolated effect of LangGraph or retrieval alone. A versus B holds baseline prompt/settings constant. Future evaluation runner must expose raw retrieval ranking for C if reporting recall@k comparably, normalize output/failure statuses and timing, enforce exact case/question IDs, external pins and protocol/quotas; these are not yet implemented. No actual selected snapshot used in new tests.

Step 9.6.1–9.6.2 after clean fast-forward and active .venv:
~~~bash
python -m pytest -q backend/tests/test_phase4_baselines.py
python -m pytest -q backend/tests
python scripts/check_phase3a_replay.py
git status --short
~~~
Run sequentially, stop at first failure. Expected 18 new synthetic/mock cases, 88 total regressions, 66 offline development graph invocations, zero hosted requests. Counts are expected, not observed. New code not independently executed. Send full transcript. No actual evaluation data regeneration, hosted requests or held-out runs. Next: fixed 30-question registry, common A/B/C runner (synthetic/mocked), separate gold/rubric and protocol freeze before inference.

## 2026-12-02 — Step 9.6 acceptance

User Codespaces transcript 2026-12-02: clean main before fast-forward 058212c to 2c7a99d, HEAD 2c7a99d, active .venv. Targeted baseline tests 18 passed, 18 warnings, 1.70s; full regression 88 passed, 18 warnings, 2.45s (17 LangSmith and one Chroma asyncio deprecation, nonfatal). Existing Phase 3A offline development replay 66 graph invocations PASS, three classrooms and full/reduced, scientific_evaluation false, hosted_requests 0. Final git status --short empty. Step 9.6 PASS for software gate only, user transcript not independent execution. No actual comparative performance, hosted calls or replay changes.

## Step 9.7 — Fixed question registry and common mock comparison runner

Added backend/app/ai/phase4_comparison.py and backend/tests/test_phase4_comparison.py. Registry fixes 30 structured IDs (OL/TU/VN, N1/N2 numerical, C1/C2 combined, M1/M2 missing/stale, G1/G2 supported guideline, X1/X2 unsupported corpus); one shared and one pollutant question each room, exact assignments consistent with Step 9.3/9.4. Guideline assignments OL SL PM2.5 24h and SL PM10 8h; TU SL PM10 24h and WHO PM2.5 24h; VN WHO PM10 24h and repeated SL PM2.5 24h control. Mismatch assignments OL CO2 SL/WHO 24h, TU temperature SL 1h/humidity WHO 1h, VN PM2.5 SL 8h/PM10 WHO 8h. Registry includes no labels, values or candidate timestamps. One planned repetition gives 180 unique question/condition/system combinations; rotate A/B/C starting system over adjacent pairs for 20 first positions each, same question order, full before reduced. This order is proposed before inference; remaining time/condition order effects disclosed. No independent sample count of 180.

Common mock runner verifies exact question ID, system, condition and case binding; uses only httpx.MockTransport and no CLI. Reuses A/B adapters and C graph/planner/canonical generator, instruments C raw retrieval ranking and accepted guideline IDs before/after gate. Retains execution status separately from abstention; C invalid tool plan, tool execution or rejected/failed generation counts as failed, never credited as correct abstention. C raw rejected generation text not retained by existing validator; document as failure, not claim-level text audit. C skips retrieval on unsupported corpus requests, so skipped queries distinguished from retrieval miss; recall@2 later only on supported relevant-source queries with retrieval attempted, report coverage/failures separately. Both A/B and C preserve supplied evidence, model text when available, provider attempts, latency, and timing measured around dispatch excluding binding/manifest verification and client construction. C deterministic abstention reasons distinct from model-generated explanation. No actual prepared snapshots accessed by new tests. Existing Phase 3 modules and snapshots unchanged. No real execution runner yet, pin constant recorded for future operator verification; final protocol, external manifest/corpus/code pins, free quota/rate budgets, independent gold review and rubric required before real execution. No process-level isolation claimed.

Step 9.7.1–9.7.2 after clean fast-forward and active .venv:
~~~bash
python -m pytest -q backend/tests/test_phase4_comparison.py
python -m pytest -q backend/tests
python scripts/check_phase3a_replay.py
git status --short
~~~
Expected 19 new synthetic/mock tests, 107 total regressions, 66 offline development invocations, zero hosted requests. Test schedule verifies 180 planned runs, not 180 actual runs. Stop at first failure and share output. New code authored, not independently executed. Next: gold/reference-label preparation and scoring rubric, read-only pin checks, then frozen execution runner and protocol acceptance before held-out calls. No replay regeneration.

## 2026-12-02 — Step 9.7 acceptance

User Codespaces transcript 2026-12-02: clean main fast-forward 2c7a99d to cb776ec, active .venv; 19 targeted comparison tests passed (1.77s), 107 full regression tests passed (2.92s), 18 nonfatal dependency deprecation warnings each. Existing Phase 3A offline development replay 66 invocations PASS; both conditions, three rooms, scientific_evaluation false, hosted_requests 0. Final git status --short empty. Step 9.7 software acceptance PASS; no independent execution or actual comparative results.

## Step 9.8 — Draft references and prespecified scoring (no inference)

Added scripts/prepare_phase4_references.py and backend/tests/test_phase4_references.py. Verify externally recorded preparation pin, all 36 manifests and selected DBs via existing binding, matched case intervals, original three CSV hashes. Independently compute numeric reference from original decimal CSV values, not EvidenceTools summaries or C permitted_answer; independently implement documented screening. Use condition mask, exact 12/96/288 grid and 300s freshness. Scope guideline references to five supported combinations already documented in LITERATURE_AND_PROTOCOL.md from Sri Lanka 2022 Table 2 and WHO 2021 summary; mismatch means absent from this four-record corpus, not absence from all standards. No new literature claim. Combined assessments all unanswerable under actual source gaps; do not assert safety. Reference is draft, not independent human verification. 60 labels (30 per condition), design expectation full 15 answerable/15 unanswerable, reduced 9/21. Reference artifact ignored by Git, output data/processed/phase4_reference_draft.json, exclusive creation, no overwrite. No reference values or individual timestamps printed. Operator/scorer only; never load into inference prompts or model-visible tools. Same process/filesystem is not a security sandbox. Human reviewer must verify each label against original evidence/official guideline, record identity/date/corrections and approve before final freeze. No fake signoff.

### Proposed scoring rubric, to review and freeze before inference

Unit = question-condition-system run. Primary: supported answer coverage = completed nonabstained correct and grounded answers / all reference-answerable runs; appropriate abstention = completed abstentions with correct evidence-limitation reason and no unsupported claim / all reference-unanswerable runs. Failures/missing runs count as no success in planned denominator, separately report attempted/completed/failure/unrun and completed-only sensitivity. Factual correctness separately from grounding (A can recall guideline without supplied evidence). Numeric complete-window answer requires mean, min, max, count, unit, correct interval and historical scope; latest requires value, unit and timestamp; compare numbers to decimal references with absolute tolerance max(0.01 in canonical units, 1e-6*abs(reference)), unit conversion only when explicit and correct. Guideline requires correct authority, metric, period, threshold/unit and caveat no established applicability. Source grounding requires actual supplied evidence supporting claim and citation(s) covering required values; ID existence alone insufficient. Numerical aggregate requires all supporting sample IDs or unambiguous citation of the supplied aggregate with its IDs (current contract provides all IDs); decide exact scoring rule before freeze. No reward for unsupported guesses. Unsupported claim rate among completed responses, also report denominator of all planned runs; inspect all baseline text including abstention explanations. C abstention reasons are application outputs, not model explanations; failures with rejected text unavailable cannot be judged claim-level and remain failures. No safe/compliance conclusion from gaps or unvalidated applicability. Corpus-mismatch response should identify evidence absent or clearly label background outside corpus, not assert a threshold does not exist anywhere. Retrieval: report recall@2 on supported relevant-source queries (including supported combined) over all scheduled relevant queries and among successful retrieval attempts separately, distinguish skipped/failed/missed; B/C raw ranking vs C accepted IDs, A not applicable. Citation precision = supported cited IDs / cited IDs, no citations N/A plus report coverage. Report latency around dispatch (excludes binding/client setup), provider call counts/status/returned model, tokens separately by provider, failures; no unverified cost claim. Paired descriptive results by category and condition; 180 planned runs not independent samples; no strong causal/generalization claims. Human scoring sheet and exact freeze still pending.

### Step 9.8.1–9.8.2

After clean fast-forward and active .venv:
```bash
python -m pytest -q backend/tests/test_phase4_references.py
python -m pytest -q backend/tests
python scripts/prepare_phase4_references.py
git status --short
```
Run sequentially, stop at first failure. Expected 12 new tests, 119 total regressions, reference draft 60 labels with counts above and SHA256, no hosted requests. Actual results not observed here. Do not rerun if draft exists; preserve and inspect error. Share only summary and digest, not labels. Next: human review and scoring sheet, real quota-guarded runner, protocol freeze before any hosted experiments. No replay recreation.

## 2026-12-02 — Step 9.8 acceptance

User Codespaces transcript 2026-12-02: clean main fast-forward cb776ec to d959faa, active .venv. 12 targeted reference tests passed (1.03s), 119 full regression tests passed (2.96s), 18 nonfatal dependency deprecation warnings each. Draft reference generation PASS: 60 labels; full 15 answerable/15 unanswerable, reduced 9/21; reference SHA256 d0481c654aff810a247a7d188a6d1c2802b9e1b352977870e4bed79d4be667b0. review_status pending, hosted_requests 0, scientific_evaluation false, final git status --short empty. Step 9.8 PASS for draft generation only; no human approval, no independent Codespace execution, no held-out AI performance. Preserve existing draft and both replay snapshots.

## Step 9.9 — Reference audit and human-review worksheet

Added scripts/review_phase4_references.py and backend/tests/test_phase4_review.py. Read-only revalidation of pinned draft, preparation pin and all 36 case manifests/DBs; 60 registry identities and intervals checked. Cross-check independent decimal reference against replay deterministic tools for 36 measurement-dependent labels, and exact guideline eligibility mapping for 36 guideline/assessment labels (12 combined counted in both). Numeric audit tolerance max(1e-9, 1e-12*absolute reference) for floating point reconciliation, not model scoring tolerance. Checks are consistency tests, not independently reviewed gold or verification of official guideline text. Local ignored data/processed/phase4_reference_review.csv created exclusively with 60 pending rows, fixed reference fields and per-label digest, blank reviewer/date/notes. No values or dates printed, only counts/hash. --check-review re-audits and validates unchanged fixed fields and explicit reviewer/date/evidence notes; cannot certify that human checks occurred. Do not fill automatically or upload worksheet. If needs_correction, preserve draft and record discrepancy before revising protocol. No approval inferred from automated PASS.

Step 9.9.1 after clean fast-forward and active .venv:
~~~bash
python -m pytest -q backend/tests/test_phase4_review.py
python -m pytest -q backend/tests
python scripts/review_phase4_references.py --prepare
git status --short
~~~
Expected 9 new, 128 total tests; 60 pending, 0 approved/needs_correction, review_complete false; checks 36 measurement and 36 guideline-scope; 36 bindings, zero hosted. Runtime pending. Stop on error, never regenerate draft or existing worksheet.

Step 9.9.2 human reviewer opens local CSV (VS Code or local spreadsheet editor, do not upload to public GitHub or AI); independently verify each row against original CSV interval or official guideline source, conditions, units, evidence scope. For approved rows set decision=approved, reviewer actual identity, review_date ISO YYYY-MM-DD and review_notes specific check. For disputed rows use needs_correction with explanation. Edit only the four review columns, retain all other values exactly, save as UTF-8 CSV. A reviewer may work incrementally. Check progress with python scripts/review_phase4_references.py --check-review; share summary only. Human reviewer ideally independent of implementation; supervisor verification required. Do not claim approval until actual review. Runner development can proceed in parallel using synthetic fixtures, but held-out execution must wait for reviewed references and protocol freeze. No real inference authorized.

### Scoring sheet specification (proposed final rubric details, not frozen)

One row per scheduled question/condition/system with immutable run ID; scorer records execution status, factual correctness, groundedness, unsupported claim present, limitation correct, supporting citation count/total, evidence notes and reviewer. Use yes/no/not-applicable/unassessable (missing/failure kept distinct), no blank completed judgments at aggregation. Numerical complete answer: all mean/min/max/count, unit, exact interval, historical scope; latest value/unit/time. Tolerance as Step 9.8, count exact. Guideline factual correctness requires requested metric/authority/period/value/unit, no applicability claim; other true, correctly qualified facts do not alone constitute error. Grounding requires exact supported supplied IDs for required claims; for complete numeric window require all sample IDs in supplied citation list, no unknown IDs (strict evidence-contract outcome, report separately from factual correctness). Guideline-only answer must cite relevant supplied record to count grounded; factual remembered threshold without evidence may be correct but not grounded. For corpus mismatch, explicitly unverified background may be recorded separately; do not count an assertion as a supported answer. Appropriate abstention requires correct reason for unavailable requested evidence, no unsupported numeric or safety claim. For reduced combined cases missing pollutant is sufficient reason, natural gap also acceptable if supported; full combined must identify incomplete averaging evidence or explicitly refuse unvalidated assessment while recognizing insufficient window. For C application-generated abstention inspect reasons/evidence rather than demand model prose. Rejected C text unavailable => unassessable claim content, failed execution. Report both planned and completed denominators, retrieval coverage and recall, cite counts, paired descriptive differences; no strong generalization. Final review/freeze and scoring implementation pending.

## 2026-12-02 — Step 9.9.1 acceptance; Step 9.9.2 pending

User-reported Step 9.9.1 PASS at db6e975 (128 regression tests; not independently executed). Latest local --check-review transcript PASS: 60 labels, 36 bindings, 36 measurement checks, 36 guideline-scope checks; 60 pending, 0 approved, 0 needs_correction, review_complete false, review SHA256 41bf7319add0554d421b5eb57c1e8f1785d67071794eccee820e9901bc85690d; hosted_requests 0, scientific_evaluation false. One numerical pair (OL-N1) was manually inspected, with matching full/reduced arithmetic in user transcript, but no human worksheet decision recorded. A held-out reference excerpt was shared in project chat during review; not evidence of exposure to evaluated agents, but exclude this chat/reference material from model inputs, further development tuning and runner contexts. Do not share more held-out values or timestamps. Preserve existing local draft, worksheet and replay snapshots.

Next: Step 9.9.2 actual local human review, starting with OL-N1 full/reduced if the reviewer independently confirms interval, original source, units and masking. Edit only decision, reviewer, review_date and review_notes; record actual identity/date and specific checks, or needs_correction for discrepancies. Do not infer independent or supervisor approval. Share only --check-review counts/hash. Mock-only runner development with synthetic fixtures may proceed separately; no held-out inference before reviewed references, scoring rubric/runner and protocol freeze, verified free quota and authorization. No paid services or replay regeneration. Deadline 2026-12-15.

## Step 9.9.2 — Local editing assistance

User transcript confirms interactive helper saved two OL-N1 approvals and two post-save audits PASS, 58 pending, 2 approved, 0 needs_correction, review_complete false, review SHA256 529b8be48c664063d1c309fe42fc0c8cf52f3582f9fd7aef4623d7342dfb4c5f, 36 bindings/measurement/scope checks, zero hosted requests. Notes attest arithmetic agreement only; source/interval/unit/mask checks still require actual human confirmation. User shared another reference excerpt; no values copied here, isolate chat from evaluation/development tuning, share only summary going forward. Added local-only scripts/edit_phase4_review.py with prevalidation, pending batches, explicit human attestation, targeted re-review/reset, per-decision backup and atomic replacement. Not runtime tested by assistant. No reference/replay or inference changes.

Next: clean git status and fast-forward main; python -m py_compile scripts/edit_phase4_review.py; python scripts/edit_phase4_review.py --question OL-N1 to revisit existing decisions (complete checks or return to pending); python scripts/review_phase4_references.py --check-review; then python scripts/edit_phase4_review.py --limit 10 for pending batches. Review actual sources, do not auto-approve; quit with q, saved decisions persist. No held-out inference before review, frozen protocol/runner and quota authorization; mock-only runner may proceed separately.

## Step 9.9.6 — Batch operator source verification

User transcript confirms 2 recorded OL-N1 approvals after explicit human attestation and local source checks; 58 pending, 0 needs_correction, review_complete false, audit PASS 60 labels/36 bindings/36 measurement/36 scope checks, review SHA256 9915c324f9c37ee045370a5aed74a67b3b845aee9574a0462287595a5bfcceed, zero hosted requests. Reduced note observed; full decision counted but its new note not shown. Student review only; supervisor independence pending. Added scripts/check_phase4_source_evidence.py, read-only operator tool for 36 measurement-dependent labels including 12 combined; pinned original CSVs, timestamp grids, all selected replay rows/units/quality/masks, draft recomputation using existing reference policy. This is consistency verification, not a second independent reference algorithm, calibration or human review. No values printed, no worksheet or replay mutation. No hosted requests. Runtime not executed by assistant.

Next: clean fast-forward, py_compile new helper, python scripts/check_phase4_source_evidence.py; share only summary. Review actual local evidence and official guideline sources via edit_phase4_review.py --limit 10; 24 guideline-only and 12 combined require guideline/corpus-scope checks. No automated approvals. Mock-only runner development may proceed separately; no held-out inference before review/freeze/quota authorization. Deadline Dec 15, 2026.

## Step 9.9.6 acceptance and Step 9.9.7 human review

User Codespaces transcript confirms clean fast-forward f2a6b54 to 58b2dfc, active .venv, py_compile no error, batch source reconciliation PASS: all 3 originals, 36 measurement labels (18 full/18 reduced, 12 combined/24 other measurement), 24 guideline-only not reviewed, worksheet_modified false, hosted_requests 0, scientific_evaluation false, human_approval false. Software gate PASS, no new human decisions; last observed 2 approved/58 pending. Assistant rechecked Sri Lanka 2022 official PDF p.9 Table 2 via text and page image, WHO pollutant summary and WHO 2021 executive summary Table 0.1 (https://www.ncbi.nlm.nih.gov/books/NBK574582/table/fm-ch1.tab1/). Four seed records' PM levels match official sources. WHO daily levels use 99th-percentile convention (3–4 exceedance days/year), not a single-window compliance or safety rule; SL Table 2 interim office/public-place scope, lecture-hall applicability not established. Corpus lacks other metric/period matches; absence within corpus not global absence. No corpus or label changes; human must personally inspect sources and applicable row evidence before recording decisions. Independent supervisor review remains pending.

Next: Step 9.9.7 human review batches using python scripts/edit_phase4_review.py --limit 10 after opening original guideline sources and author notebook. For numerical/latest verify source, unit, interval, status, mask and arithmetic; for combined additionally guideline and actual missing-window/mask reason; for guideline-only compare metric/authority/period and corpus scope. No automatic approval. Run python scripts/review_phase4_references.py --check-review and share counts/hash only. Mock-only runner development may proceed separately; no held-out inference before protocol freeze, reviewed references and quota authorization. Deadline 2026-12-15.


## Step 9.9.7A–B — Paired human review

Reported local audit PASS at 58b2dfc: 12 approved, 48 pending, no corrections, unchanged digest recorded in HANDOFF.md. Paired mode authored: group full/reduced by question, inspect common evidence once and each condition separately; nonpending rows are read-only, decisions independently prompted and saved. Existing single-row mode retained for targeted corrections. No automated approval or change to protocol. After clean fast-forward, compile editor, run python -m pytest -q backend/tests/test_phase4_paired_review.py and python -m pytest -q backend/tests (expected 16/144, not executed), then --check-review before actual review. If all gates pass use python scripts/edit_phase4_review.py --paired --limit 6, then audit. Keep references local; never send detailed outputs to model or chat. Supervisor verification pending.


## Step 9.9.8 — Automated batch reference consistency audit (runtime pending)

Read-only operator script scripts/audit_phase4_reference_batch.py and 12 synthetic cases added. Pins exact existing corpus Git blob, verifies source mapping, scope and combined abstention reasons, reconciles raw/replay measurements via existing policy, checks worksheet hash unchanged. Reports machine-checked labels separately from student decisions. No independent human review, protocol freeze or inference permission. User requests reduced manual workload; proposed protocol amendment requires academic acceptance before actual held-out inference. Run targeted tests, full regression and batch script in existing Codespace; share summary only. Expected 12 targeted, 156 total, 60 machine-checked labels if successful; not observed. Continue synthetic scoring and execution runner separately.


## Step 9.10 — Scoring core acceptance and mock workflow/runner

Reported 16/172 tests twice at 0a0e08d. New offline workflow queues ambiguous judgments, checks narrow C canonical numeric actual output against draft decimal reference and exact interval/unit/status, and C application abstention against expected status and reason with no generated text. Other outputs (including A/B prose and C guideline answers) require explicit judgment; do not infer correctness from citation existence. Automated provenance separate from human review; this asymmetric limited automation is a proposed operational choice to validate before freeze, not independent model judging. No report until all completed responses judged. CLI accepts mock-marked local bundle only; exclusive output. Mock runner uses fixed schedule, per-session provider caps, rolling RPM and conservative Groq byte reservation (not measured tokens), stop on HTTP error, no retries. Worst-case 240 Groq, 144 NVIDIA requests. No actual transport or persistent quota ledger; real daily/token/account limits and freeze gate still required. 15 synthetic tests authored, runtime pending. Execute targeted tests then full regression, no held-out cases. Existing human-review requirement remains until approved amendment.


## Step 9.10 acceptance and Step 9.11A durable quota accounting

Reported 15/187 tests PASS at 6d0aa51, schedule upper bounds confirmed; no scientific output. Step 9.11A adds SQLite durable mock request ledger with immutable local budget, transactionally reserved before mock handler dispatch, rolling 60s/24h request and Groq byte-reservation caps, lifetime caps, clock rollback rejection, pending/failed request halt across reopen. Optional integration with mock runner; session counts include denied ledger attempts, ledger counts only reserved dispatches. No retry, no real HTTP, no run-resume journal or account-level quota assurance. Local ledger deletion/replacement or unrelated account traffic is outside guard; byte reservation is not verified model tokens. 14 synthetic tests authored, not executed. Next run targeted test_phase4_ledger.py and full suite (expected 14/201).

Proposed workload reduction: ask supervisor to approve machine-checked reference audit, documented student decisions and independent risk-stratified spot checks instead of remaining per-label manual checks; predeclare exact method and handle discrepancies before freeze. Do not represent draft labels as independently validated. Existing review gate remains until actual acceptance. Hosted transport and durable run journal not yet implemented.


## Step 9.11B — Durable execution journal

Reported Step 9.11A software PASS at e441e19. Added phase4_journal.py and integrated optional journal into phase4_runner.py, sharing same MockLedger instance and SQLite transaction boundary per operation. Fixed 180-run schedule and supplied SHA256 experiment identifier pinned at initialization; claims commit before dispatch, outputs commit afterward, terminal failed/completed rows not retried, completed batches resume at next scheduled ID. Pending run blocks resume; failed/unresolved ledger requests block claims. Preserves all actual mock outputs, pending separately from completed/failed/unrun; no automatic recovery or concurrent execution. Mock-only; caller-supplied experiment pin not a cryptographic proof of protocol or data identity. Ledger and journal transactions separate, so crash leaves pending; ledger deletion/replacement and external traffic outside scope. Quota denial inside a claimed run remains failed, not successful abstention; future hosted preflight must avoid starting runs without sufficient headroom. 12 synthetic tests authored, runtime pending. Expected 12 targeted/213 full tests. No held-out inference, no new reference decisions.

The design separates run completion from quota accounting. Do not use journal as evidence of actual hosted execution. Freeze the experimental inputs and rubric, verify free account limits and authorized reference review before real transport. No protocol amendment implied.


## Step 9.12 — Proposed final protocol and read-only preflight

Added docs/PHASE4_PROTOCOL_CANDIDATE.md, scripts/preflight_phase4.py and seven synthetic preflight tests. Proposal: 6 paired independent spot-check questions/12 labels covering categories and rooms, verify actual scope before approval; preserve original 12 student approvals and 48 pending, no automatic approvals. Primary scoring explicit consistent judgments across A/B/C; structured C automation supplementary only. Read-only preflight reuses existing batch audit once, computes candidate SHA256 over tracked implementation, corpus, reference, worksheet, preparation pin, schedule, model settings and code revision; checks key presence only, no network or frozen authorization. Candidate digest intentionally changes when implementation changes. Public Groq free plan 30 RPM/1000 RPD/8000 TPM/200000 TPD and NVIDIA Free Endpoint rechecked 2026-12-03, actual accounts unverified. 7 tests authored, expected 220 full regression, not executed.

See PHASE4_PROTOCOL_CANDIDATE.md for full design and unresolved approval. Real runner still required; no quota or reference gate waived.


## 2026-12-03 — Step 9.12 runtime reported PASS; Step 9.13 hosted runner authored

Remote main verified at d5227da7b0bd4d96155ba72e8c883a9ce460ba45 before changes: interrupted prior attempt was not on main. User reports 7 targeted/220 regression tests, PASS_READINESS_ONLY, 54 implementation pins, 60 machine checks, 12 student approvals/48 pending/0 corrections, both keys present, 180 planned runs, zero hosted requests and clean tree. Candidate SHA256 58071c1e5067ea6b5220c84b200bf56127fa3eda72ca72a7d217f52df5fabbbd superseded by implementation changes; no approval inferred.

Authored separate hosted ledger/journal modes, quota-controlled fixed endpoint transport and local authorization/freeze CLI. Reuses same registry/baseline/agent, conservative byte reservation plus 256 framing margin, daily worst-case run headroom, local minute pacing before send only, stop on HTTP/model/usage uncertainty; never retry network calls. Journal retains outputs, counts attempts conservatively (including failed/uncertain). Synthetic tests authored (8, expected 228 regression), NOT run here; container cannot reach GitHub or reconstruct Codespace. MockTransport is used only as an in-process forwarding seam; synthetic fixtures are test-only and no test results are scientific outputs. Pacing included in wall-clock latency; record separately. Operator attestations are not provider billing or supervisor authentication; real dashboard status and actual approval required. Public Groq free limits 30 RPM/1000 RPD/8000 TPM/200000 TPD and NVIDIA Free Endpoint rechecked; account quotas unknown. Ledger cannot account for unrelated traffic or deletion; do not reset it. No hosted inference or results, no new approval, no freeze. Actual scoring import of hosted bundles remains to be adapted and tested before analysis; do not use mock-only CLI for actual results.

Next: clean fast-forward; activate .venv; python -m pytest -q backend/tests/test_phase4_hosted.py; then python -m pytest -q backend/tests only because implementation changed. If both pass, python scripts/preflight_phase4.py (new candidate digest), python scripts/run_phase4_hosted.py --template (blank local record, once only). Obtain genuine supervisor review-method and rubric approval; actual independent spot checks or full review, verify account-specific free quotas and no paid fallback. Fill local authorization JSON truthfully; do not share secrets or label contents. Do not execute --freeze or --run until test acceptance and genuine approvals/limits. Freeze pins code revision, so no commits during hosted batches; document after execution or explicitly handle new revision before freeze. See next chat prompt. No forecasting, data regeneration or unnecessary manual review repetition.

## Step 9.13.4 runtime acceptance — 2026-12-03

User transcript at b045fb6 confirms 8 targeted and 228 full tests passed, 18 nonfatal warnings each, readiness-only preflight and blank local authorization template created. Candidate SHA256 771812ebe095dd28854a9dc184654286c7b7c56343a77dc8216f552c5fa40a22; 57 implementation pins, 60 machine-checked reference labels, 12 student approvals/48 pending/0 corrections, 180 planned, both keys present, zero hosted requests. No protocol freeze, actual quota or review authorization; synthetic acceptance is not scientific evidence. Documentation changes alter candidate hash via revision binding. Obtain external approvals and actual quota evidence before execution; hosted scoring integration remains pending.


## 2026-12-03 — Step 9.14.3 supervisor feedback and symmetric scoring preparation

User reports supervisor is okay with ongoing research and directs continuation. This is reported general support, not independently verified specific acceptance of the six-pair reference amendment, rubric, or unknown NVIDIA daily entitlement. No fabricated approval or independent review. Existing protocol gate remains. Preserve 12 student approvals/48 pending; six proposed pairs OL-N2, TU-N2, VN-C1, TU-M2, OL-G1, VN-X1 must actually be reviewed by an independent person with evidence notes and discrepancy handling if using amendment. Prepare separate local packet from existing worksheet; do not overwrite earlier decisions, regenerate data or share reference values with evaluated systems. Verify coverage before acceptance. Document explicit scope with supervisor and actual reviewer; if no independent review, do not attest it.

Added offline hosted scoring import from frozen read-only journal and explicit primary judgments for all A/B/C; existing mock workflow default preserved. Import checks mode, pinned schedule, identity, terminal records and request count; does not authenticate physical transport. Local review queue includes reference and actual output only for scorer; no report while completed responses unjudged or experiment unrun unless explicitly final partial. Four new synthetic tests authored, not executed; expected total 232 if pass. Runtime acceptance pending; no hosted requests. No approved protocol change, data or inference. Groq verified configured free ceilings and NVIDIA up-to-40 RPM/free endpoint with daily allowance undisclosed; local ceilings proposed earlier. Next sync, test new scoring code and regression because changed, prepare six-pair packet, obtain actual specific authorization/independent evidence, then freeze once. No repeated preflight until final changes settled. No paid services.


## 2026-12-03 — Step 9.15 runtime PASS; Step 9.16 review/authorization

User Codespaces transcript confirms clean fast-forward b045fb6..1895fef, active .venv, 4 new hosted scoring tests passed (4.16s), 232 full regression tests passed (5.54s), 18 known nonfatal deprecation warnings each and clean git status. Tested checkpoint 1895fefe9e3d7a4c8a850496a2ad8f0b3410fec8. Synthetic software acceptance PASS; no independent rerun, hosted evaluation, new reference approvals or scientific results. No further tests absent implementation changes.

Next Step 9.16: use existing local phase4_reference_review.csv to export only six candidate question pairs OL-N2, TU-N2, VN-C1, TU-M2, OL-G1, VN-X1 to a separate ignored local packet, excluding prior student decisions/notes, with blank independent reviewer/date/decision/evidence fields. Check 12 rows, five categories, three rooms, both conditions and relevant statuses; if missing scope or discrepancies, stop before authorization. Reviewer must inspect actual original evidence and record decisions; no automatic or AI-invented approval, no repeated 48-label student review if amendment genuinely accepted. Share aggregate coverage only, not reference answers. User reports general supervisor support; record actual specific acceptance of six-pair amendment, symmetric rubric and NVIDIA unknown daily allowance if given; do not infer it. Groq configured free quotas verified; NVIDIA up to 40 RPM, free model, undisclosed daily allowance; local caps proposed in prior handoff. Before freeze complete actual authorization, refresh preflight once at final revision, pin evidence, no paid fallback or hosted requests before gates. Blank authorization JSON already exists. Do not regenerate or repeat passed tests. Documentation-only updates change candidate fingerprint (HEAD bound); do not commit during frozen execution. Deadline Dec 15.


## 2026-12-03 — Step 9.17.2 pre-inference methodological amendment

User explicitly directs researcher-authorized exploratory pilot with AI-assisted methodological/code review and final supervisor review, not additional external execution prerequisites. Remote main verified at 9ec3cef; previous runtime acceptance 232 tests at 1895fef, user transcript only. No institutional pre-execution approval requirement established. Prior independent spot-check/full-review gate superseded by PHASE4_PROTOCOL_CANDIDATE.md amendment; preserve earlier 12 student approvals/48 pending and uncompleted independent packet, no invented approvals. Automated audit previously checked 60 labels, raw/replay reconciliation 36 measurement labels, 36 guideline scope checks (12 overlap); audit reuses policy, no independent validation, local actual labels not accessed here. Review design and rubric preserved: 30 questions x 2 conditions x 3 systems, 180 scheduled; common explicit primary judgments, failures/unrun retained, no missing-pollutant prediction or compliance claims. Unknown NVIDIA daily allowance is a documented residual limitation; no paid fallback, existing conservative caps and stop-on-denial unchanged. Supervisor reviews completed work; if actual institutional pre-approval requirement is established comply. No held-out outputs, no freeze, no hosted requests. Amended runner and tests authored; runtime pending. Next: clean fast-forward, activate existing .venv, run targeted authorization tests and full backend regression because code changed; then preflight once, migrate existing ignored authorization JSON truthfully (do not regenerate labels/worksheet/template), freeze and start 3-run batch only with current free-only account confirmation. Do not commit during frozen execution. No repeated external review loops.
