# Literature and Experimental Protocol

## Candidate literature

Verify metadata, full-text availability, methodology
and relevant claims before final thesis citation.

### Foundational RAG

Lewis et al. (2020):
Retrieval-Augmented Generation for Knowledge-Intensive
NLP Tasks.

https://proceedings.neurips.cc/paper/2020/hash/6b493230205f780e1bc26945df7481e5-Abstract.html

### RAG evaluation

Es et al. (2024), RAGAs:
https://aclanthology.org/2024.eacl-demo.16/

Saad-Falcon et al. (2024), ARES:
https://aclanthology.org/2024.naacl-long.20/

### Research methodology

Peffers et al., Design Science Research Methodology:
https://doi.org/10.2753/MIS0742-1222240302

### Closely related candidate studies

Agentic RAG for building environmental monitoring:
https://doi.org/10.1016/j.enbuild.2025.116276

Air quality GraphRAG:
https://www.mdpi.com/2813-4168/4/1/6

### Environmental guidelines

Sri Lankan Indoor Air Quality Guidelines:
https://eohfs.health.gov.lk/environmental/images/2022/IAQ_Guidelines_2022.pdf

WHO Global Air Quality Guidelines (2021):
https://www.who.int/publications/i/item/9789240034228

## Literature review requirements

Record:
- Authors and publication date
- Title and DOI
- Research methodology
- Technologies
- Findings
- Limitations
- Relevance to our research
- Access and verification status

Do not claim a systematic review or confirmed novelty
without sufficient evidence.

## Experimental configurations

System A:
Baseline LLM with structured measurements and
deterministic analysis tools, without guideline retrieval.

System B:
Same LLM and analytical tools with basic RAG.

System C:
Same underlying model, tools and knowledge corpus,
with controlled LangGraph orchestration and evidence checks.

System C versus System B evaluates the combined workflow,
not the isolated effect of LangGraph itself.

## Sensor availability experiment

Condition 1:
Complete measurements from a documented public dataset.

Condition 2:
Same dataset with CO2 and PM measurements withheld.

Condition 3:
Additional stale, missing or conflicting evidence cases.

Keep withheld ground truth and gold answers inaccessible
to the evaluated agents.

## Evaluation dataset

Initial pilot: 30 held-out questions.

- Numerical analysis: 6
- Guideline retrieval: 6
- Combined reasoning: 6
- Missing or stale evidence: 6
- Misleading or conflicting evidence: 6

Separate development and evaluation questions.

This is a pilot sample, not evidence of broad
statistical generalizability.

## Evaluation metrics

- Answer correctness
- Numerical accuracy
- Supported-claim rate
- Citation accuracy and coverage
- Retrieval recall@k where relevant passages are labelled
- Appropriate abstention
- Unsupported factual claims
- Supported assessment coverage
- Response latency
- Token usage and API cost

Score abstention and coverage separately so that
abstaining on every question cannot win.

Use human-reviewed reference answers and deterministic
checks. LLM judges may supplement but not replace them.

Record model settings, corpus version, data snapshots,
rubrics, experimental outputs, denominators, paired
differences, uncertainty and failure cases.

## Cost evaluation

Record dated sensor prices, quantities, currency and
deployment assumptions.

Reduced hardware cost does not demonstrate equivalent
pollutant measurement capability.

## Existing ML work

Previous thesis material describes 10-minute CO2
forecasting using a public dataset.

Later occupancy estimation discussions are inconsistent
with that methodology and remain unverified.

Audit actual source code and experimental results
before retaining either model.

Neither is required for the core RAG experiment.
Confirm MLflow requirements with the supervisor.

## Phase 1 targeted verification — 2026-11-30

Not a systematic review; source-level verification is scoped to claims below.

| Source and verification | Method and relevance | Limitation for our study |
|---|---|---|
| Lewis et al. (2020), NeurIPS 33, publisher abstract checked (link above) | Retrieval plus parametric generation motivates RAG | Not an indoor monitoring or missing-sensor evaluation |
| Es et al. (2024), RAGAs, ACL abstract checked | Separates context relevance, faithfulness and generation quality | Automated metrics are supplementary, not ground truth |
| Saad-Falcon et al. (2024), ARES, ACL abstract checked | Learned judges with human annotations for statistical correction | Do not transfer its reported accuracy to our pilot |
| Peffers, Tuunanen, Rothenberger and Chatterjee (2007), JMIS 24(3), 45–77, publisher abstract checked: https://www.jmis-web.org/articles/765 | Design science artifact development and evaluation | Does not establish empirical performance of this artifact |
| Arslan, Munawar, Mahdjoubi and Manu (2025), Energy & Buildings 347, 116276, DOI 10.1016/j.enbuild.2025.116276; abstract and Table 3 extracted from https://uwe-repository.worktribe.com/OutputFile/14817738 | ThermalComfortBot combines BIM, sensor and external data; authors report 94% vs 82% accuracy for agentic vs standard RAG with Llama 3.1 | Different thermal comfort context and evaluation; no transfer of metrics or claim of first indoor Agentic RAG. PDF screenshot access returned 403; text available |
| Mountzouris, Protopsaltis and Gialelis (2026), Air 4(1), 6, DOI 10.3390/air4010006; publisher abstract checked | GraphRAG with IAQ knowledge graph, evaluates retrieval and generated answers | Different architecture and setting; no claim that missing-sensor handling is absent across all literature |
| Sri Lanka Ministry of Environment (2022), Guidelines for Indoor Air Quality in Sri Lanka, p.9, Table 2; official PDF text and screenshot checked | Interim office/public-place PM2.5 50 µg/m³ (24 h); PM10 100 (24 h), 200 (8 h) | Not household Table 1; lecture hall applicability to confirm; no instantaneous comparisons |
| WHO (2021), Global Air Quality Guidelines; publication page and WHO pollutant table checked: https://www.who.int/teams/environment-climate-change-and-health/air-quality-and-health/health-impacts/types-of-pollutants | PM2.5 5 annual/15 24h; PM10 15 annual/45 24h, µg/m³ | Health guidance, not a guarantee of safety; full percentile convention and table footnotes must be verified before compliance rules |

Only the four source-labelled guideline paraphrases in knowledge_base/seed_guidelines.json
are in the initial retrieval corpus. No paper full-text corpus is claimed.
CO (carbon monoxide) must not be confused with CO2. Neither WHO PM guidance nor the
Sri Lanka Table 2 provides a CO2 threshold. No temperature, humidity, noise or lux
threshold has been approved yet. Verify appropriate standards and applicability first.
Never substitute point readings for an averaging window.

### Pilot operationalization (proposed, no results)

Use matched question/data snapshots, identical model, corpus (B/C), deterministic tools,
generation settings and question order across A/B/C; A receives no guideline corpus.
C adds bounded tool selection and evidence-sufficiency gates. Record tool calls and evidence IDs.
Use fixed evaluation time for replay and explicit provenance. Select an indoor public dataset
with verified license, units, timestamp cadence and measured pollutants before masking;
if no common dataset is secured, disclose reduced scope rather than manufacture completeness.
Hold out complete-case labels and never expose masked values to evaluated systems.
Score numerical answers against deterministic references with unit/window checks;
citation correctness requires source content supporting the claim, not only valid ID.
Report correct abstentions among unanswerable questions and supported answers among answerable
questions separately. Review each case and report paired differences with denominators;
30 questions are exploratory. If fewer completed, report actual count and missing cases.
Any performance claims require supervisor review and documented outputs. MLflow requirement
and pre-existing model evidence remain unresolved.

## Phase 2 data quality reference

US EPA, Quality Assurance for Air Sensors (https://www.epa.gov/air-sensor-toolbox/quality-assurance-air-sensors) and Enhanced Air Sensor Guidebook (2022, https://nepis.epa.gov/Exe/ZyPURL.cgi?Dockey=P1017AWL.TXT): online descriptions checked for time conventions and completeness relative to expected data. These support documenting cadence, quality and completeness, not a universal indoor threshold. Initial exact-grid 100% coverage rule and 300-second freshness are conservative engineering policies requiring dataset-specific validation; no compliance rules implemented. Source metadata and freeze snapshot must accompany later evaluation.

## Model selection and replay source

See MODEL_SELECTION.md for OpenAI 2025 model card (arXiv:2508.10925), NVIDIA model/API documentation, conditional provider acceptance and candidate Urbino dataset DOI 10.5281/zenodo.17487080 (CC BY 4.0). Vendor benchmark evidence is not local evaluation. Freeze model/settings and corpus before held-out comparisons; do not switch models mid-run.

Phase 3B.1 canonical response reproduction is a conservative output constraint, not general entailment verification. Freeze answer formats and match generation policies across A/B/C where possible; otherwise describe the combined workflow intervention. Mock cases and development replay are not held-out scoring cases.

## Phase 4A operational baseline clarification (proposed, 2026-12-02)

A/B share generation prompt/model/settings, deterministic evidence and output structure. B adds raw top-two semantic retrieval, without C relevance/answer gate. A/B may report clearly unverified recalled guideline facts; factual correctness and supplied-evidence grounding must be scored separately. C canonical generation and abstention constraints differ; evaluate combined intervention, not isolated orchestration. Retain malformed/failed executions separately from valid abstentions and score all model text including abstention explanations. No actual held-out inference or final rubric freeze. See PHASE4_EVALUATION.md.

## Phase 4A reference and scoring proposal (2026-12-02)

Independent decimal arithmetic from pinned raw source and previously verified guideline scope; draft reference labels require human review before freeze. Separate answerability, factual correctness, evidence grounding, supported coverage, justified abstention and execution failures. See PHASE4_EVALUATION.md Step 9.8 for proposed tolerance, denominators and retrieval/citation rules. No new source or performance claim.

## Phase 4A human review and rubric clarification (2026-12-02)

Draft labels generated at d959faa, human review pending. Step 9.9 specifies consistency audit, per-label review and exact citation coverage criteria as distinct from numerical factual correctness. Review scope remains original source and four-record guideline corpus, no new literature claims. Final rubric and protocol not frozen.

## 2026-12-02 — Reference audit acceptance (not protocol freeze)

Reported consistency checks passed; no actual human approvals recorded. Human review remains required. A reference excerpt was disclosed in project chat during manual review; exclude chat/reference material from evaluated system inputs and development tuning; no evidence of evaluated-agent exposure. Preserve the prespecified design and report the limitation. No new scientific claims, sources, or held-out inference.

## 2026-12-02 — Guideline source scope recheck

SL official PDF p.9 Table 2 rechecked visually; WHO 2021 pollutant summary and executive summary Table 0.1 (https://www.ncbi.nlm.nih.gov/books/NBK574582/table/fm-ch1.tab1/) rechecked. Existing four curated records agree on PM levels; WHO daily values follow 99th-percentile convention (3–4 exceedance days/year). No single-window compliance conclusion; SL lecture-hall applicability remains unverified. Corpus unchanged; no protocol freeze or human approval inferred.


## 2026-12-03 — Step 9.17.2 pre-inference methodological amendment

User explicitly directs researcher-authorized exploratory pilot with AI-assisted methodological/code review and final supervisor review, not additional external execution prerequisites. Remote main verified at 9ec3cef; previous runtime acceptance 232 tests at 1895fef, user transcript only. No institutional pre-execution approval requirement established. Prior independent spot-check/full-review gate superseded by PHASE4_PROTOCOL_CANDIDATE.md amendment; preserve earlier 12 student approvals/48 pending and uncompleted independent packet, no invented approvals. Automated audit previously checked 60 labels, raw/replay reconciliation 36 measurement labels, 36 guideline scope checks (12 overlap); audit reuses policy, no independent validation, local actual labels not accessed here. Review design and rubric preserved: 30 questions x 2 conditions x 3 systems, 180 scheduled; common explicit primary judgments, failures/unrun retained, no missing-pollutant prediction or compliance claims. Unknown NVIDIA daily allowance is a documented residual limitation; no paid fallback, existing conservative caps and stop-on-denial unchanged. Supervisor reviews completed work; if actual institutional pre-approval requirement is established comply. No held-out outputs, no freeze, no hosted requests. Amended runner and tests authored; runtime pending. Next: clean fast-forward, activate existing .venv, run targeted authorization tests and full backend regression because code changed; then preflight once, migrate existing ignored authorization JSON truthfully (do not regenerate labels/worksheet/template), freeze and start 3-run batch only with current free-only account confirmation. Do not commit during frozen execution. No repeated external review loops.
