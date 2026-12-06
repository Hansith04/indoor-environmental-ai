# Step 11 — thesis preparation and frozen scoring plan
Date: 2026-12-06. Documentation only; no new scientific outputs.

## 11.1 Thesis structure and evidence inventory
Use existing institutional thesis template; proposed chapter structure: introduction (problem, provisional literature gap, RQs); literature review (existing environmental RAG and limitations); methodology (see updated THESIS_METHODOLOGY_DRAFT.md); implementation (telemetry, retrieval, bounded graph and evidence checks); results (software acceptance, physical demonstration, comparative pilot); discussion and limitations; conclusion. Keep the comparison as the main contribution. Cite original sources only after checking bibliographic details and claim scope. No unsupported novelty, calibrated accuracy, local classroom exposure, live dashboard or external alerts claims.

## 11.2 Scorer preparation (frozen original Codespace only)
The frozen script scripts/score_phase4_hosted.py verifies the existing pin, HEAD, clean tracked tree, journal identity and request accounting. It reads the SQLite journal in read-only mode and writes a NEW exclusive JSON file. No hosted requests or automatic primary judgments. At the current pause, exporting a local scoring queue is permitted; this does not change the experiment. Do not expose references or outputs to evaluated systems, modify implementation, tune prompts or regenerate any artifacts. Keep scorer queue and judgments in ignored local data/processed and back up privately. Never push them to GitHub. If any output-led change is proposed, defer to a separate future experiment.

In the original frozen Codespace:
```bash
git status --short
git rev-parse --short HEAD
source .venv/bin/activate
python scripts/score_phase4_hosted.py --output "data/processed/phase4_score_queue_$(date -u +%Y%m%dT%H%M%SZ).json"
```
Expected from last reported counts (not independently observed): pending 76, unrun 104, report_ready false, hosted_requests 133, primary_scoring explicit_judgments_only. Stop on mismatch/error; do not reset, pull, refreeze or change quota. Report only printed summary. The queue contains actual responses and reference labels; scorer-only. Every completed run requires a genuine explicit judgment with question_id, condition, system, reviewer, review_kind human or ai_assisted, factual_correct, grounded, unsupported_claim, limitation_correct, supported_citation_ids, and notes. No fabricated judgments. Use same frozen rubric across A/B/C. Blinding where feasible; output format may reveal system. Preserve reviewer provenance and final supervisor review. For now prepare queue only; actual scoring can proceed during pauses with fixed rubric and no feedback into execution. On final run completion export a fresh queue with saved judgments using --judgments and a new --output filename. Do not use --final-partial unless experiment is truly terminated, not merely quota-paused.

## 11.3 Resume scientific execution (Step 9.19.12)
Earliest last calculated local headroom 2026-12-07 12:29:30 Asia/Colombo; provider availability not guaranteed. Confirm free-only access, avoid unrelated provider use, stay at frozen HEAD 1ac3087 and use existing runner with bounded --max-runs 12 --confirm-free-tier-now only when headroom allows. Stop on guard, denial or errors. Preserve journal and pins; no retry of uncertain requests, paid fallback, pull, switch, refreeze or quota changes. Latest reported 76/180 completed, 104 unrun, 0 failed/pending, 133 successful requests.

## Results table shells
Execution: A/B/C x full/reduced, each 30 planned; completed, failed, unrun, abstained, successful provider requests and latency. Answerability: full 15 answerable/15 unanswerable, reduced 9/21 per system. Primary coverage and appropriate abstention use planned answerable/unanswerable denominators respectively, failures/unrun no success; completed-only sensitivity separately. Correctness, grounding, unsupported claims, citation support, retrieval recall@2 B/C only, accepted evidence IDs for C, provider usage and descriptive paired contrasts by condition and category. Populate only after actual judgments and frozen scorer report. Do not imply 180 independent questions or isolated causal effect of orchestration.

## Schedule targets (not guarantees)
Dec 6: update methodology and prepare local scoring queue. Dec 7–10: guarded inference and scoring in parallel, subject to free quota and review workload. Dec 11–12: complete judgments, report, paired contrasts and discussion; request supervisor verification. Dec 13–14: finish figures, citations, final review and submission package. Dec 15: submission deadline, exact cutoff to confirm. If completion is impossible, report truthful final partial results only after actual termination and scoring. No new feature scope while results are pending.
