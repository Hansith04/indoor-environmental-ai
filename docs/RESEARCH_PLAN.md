# Research Plan

## Proposed research title

Development and Evaluation of an Agentic RAG-Based
Indoor Environmental Monitoring and Decision Support
System Under Limited Sensor Availability.

## Original approved title

Development of an IoT-Based Indoor Environmental
Monitoring, Analysis and Alert System for a University
Lecture Hall.

User reports supervisor approval is available (2026-11-30); independent documentation and actual result verification not recorded.

## Research problem

Comprehensive indoor environmental sensor networks
can be financially impractical.

Temperature, humidity and illuminance sensors alone
cannot establish actual indoor CO2 or particulate
matter concentrations.

Traditional dashboards provide measurements and
visualizations but do not necessarily provide
contextual, evidence-grounded decision support.

## Proposed research gap

Limited evidence regarding the effectiveness of
evidence-aware Agentic RAG for reliable indoor
environmental decision support under incomplete sensing,
particularly in Sri Lankan university lecture halls.

This gap is provisional and requires literature
verification. Existing IoT and environmental RAG
systems must be acknowledged.

## Research questions

RQ1: Does guideline retrieval improve correctness and
groundedness compared with an LLM without retrieval?

RQ2: Does controlled agentic orchestration improve
evidence traceability, numerical accuracy and handling
of missing or stale measurements?

RQ3: How does reduced sensor availability affect
supported assessment coverage, unsupported conclusions
and appropriate abstention?

RQ4: What sensor cost and response latency trade-offs
can be documented?

## Research objectives

1. Develop a dynamic partial-sensor telemetry pipeline.
2. Develop an evidence-grounded RAG system.
3. Develop controlled Agentic AI workflows.
4. Evaluate performance against baseline approaches.
5. Investigate complete versus incomplete sensor inputs.
6. Present interpretable results through a dashboard.
7. Quantify sensor cost and measurement coverage trade-offs.

## Methodology

Design Science Research combined with a controlled
comparative pilot experiment.

Use live local telemetry to demonstrate partial sensing.
Use a documented public dataset with deliberately masked
pollutant measurements to evaluate incomplete-data behavior.

Neither alone establishes local pollutant prediction
accuracy.

Forecasting and virtual sensing remain outside the core
scope unless justified, validated and approved.

## Deadline

2026-12-15 (user-reported postponement on 2026-11-30; exact cutoff pending confirmation). Original deadline: 2026-12-01 at 23:59 Asia/Colombo.

Prioritize a scientifically evaluated AI prototype. Target internal completion on 14 December.

### Revised working schedule (proposed targets, not completed work)

| Dates (December 2026) | Milestone |
|---|---|
| 1–2 | Verify Phase 2, meet supervisor/confirm scope and MLflow, check sensors safely, shortlist licensed dataset and model providers |
| 3–5 | Phase 3: bounded LangGraph tool selection, semantic retrieval, generation, evidence checks and abstention tests |
| 6–8 | Collect feasible real observations with provenance, prepare documented replay and held-out pilot questions; freeze experimental protocol |
| 9–10 | Run matched baseline comparisons, human-reviewed scoring and error analysis; record actual outputs |
| 11–12 | Minimal dashboard/alerts, integration tests, supervisor verification of results |
| 13–14 | Thesis revisions, figures, references, reproducibility evidence and final proofreading |
| 15 | Submission buffer; confirm official cutoff |

If sensor, dataset or provider access fails, narrow claims and document limitations; do not fabricate measurements or rush unsupported results. Dashboard remains secondary to the AI evaluation.

## Phase 1 refinement — 2026-11-30

Prior indoor Agentic RAG and IAQ GraphRAG are documented in LITERATURE_AND_PROTOCOL.md.
The contribution hypothesis is a controlled evaluation of evidence sufficiency,
appropriate abstention and supported assessment coverage when measurements are
withheld, not the invention of environmental RAG. Local lecture hall framing and
novelty remain provisional; supervisor approval reported by user on 2026-11-30, no experiment results recorded.
Noise was in the original scope; current sensor availability and revised exclusion
must be confirmed with the supervisor. Prior CO2 forecasting and MLflow status unresolved.

## Pre-Phase 3 selection

Primary GPT-OSS-120B and NV-EmbedQA 1B v2 on NVIDIA hosted developer API selected pending access validation. Freeze same model/settings across A/B/C and same embedding/corpus across B/C. Candidate Urbino classroom dataset requires audit. See MODEL_SELECTION.md. No change to research questions or claim of local sensor measurements.

Provider migration before evaluation: retain GPT-OSS-120B via Groq, use NVIDIA Nemotron 3.5 Embed 1B pending verified access. Earlier selection superseded after HTTP 410. Freeze provider/models before held-out comparison.

## Phase 3B.2 development closure — 2026-12-01

Five planned hosted development cases passed (final tested checkpoint 786e74b); no scientific results yet. Next Phase 4A evaluation design and prerequisites per PHASE4_EVALUATION.md. Existing structured request and canonical generation constraints must be reflected in baseline comparisons and rubric. Keep deadline and physical hardware/academic verification parallel; no new scope or final protocol freeze implied.
