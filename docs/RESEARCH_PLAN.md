# Research Plan

## Proposed research title

Development and Evaluation of an Agentic RAG-Based
Indoor Environmental Monitoring and Decision Support
System Under Limited Sensor Availability.

## Original approved title

Development of an IoT-Based Indoor Environmental
Monitoring, Analysis and Alert System for a University
Lecture Hall.

The revised scope requires supervisor approval.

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

2026-12-01 at 23:59 Asia/Colombo.

Prioritize a scientifically evaluated AI prototype.

## Phase 1 refinement — 2026-11-30

Prior indoor Agentic RAG and IAQ GraphRAG are documented in LITERATURE_AND_PROTOCOL.md.
The contribution hypothesis is a controlled evaluation of evidence sufficiency,
appropriate abstention and supported assessment coverage when measurements are
withheld, not the invention of environmental RAG. Local lecture hall framing and
novelty remain provisional; no supervisor approval or experiment results recorded.
Noise was in the original scope; current sensor availability and revised exclusion
must be confirmed with the supervisor. Prior CO2 forecasting and MLflow status unresolved.
