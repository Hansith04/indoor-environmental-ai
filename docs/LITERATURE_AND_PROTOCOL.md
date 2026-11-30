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
