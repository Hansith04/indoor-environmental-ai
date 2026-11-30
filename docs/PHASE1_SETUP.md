# Phase 1 environment and acceptance gate (2026-11-30)

Python 3.11 or 3.12 recommended (Codespaces); no additional service purchase.
From a clean repository root:

```bash
git pull --ff-only origin main
python3 --version
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r backend/requirements.txt
python -m pip check
python -m pytest -q backend/tests
python -m backend.app.ai.phase1 "What is the Sri Lankan office PM2.5 24-hour guideline?"
python -m pip freeze > backend/requirements.lock.txt
```

Do not commit the lock until install and tests succeed; review it for local paths.
Report exact versions, test output, evidence IDs and commit hash. No credentials required.
The smoke embedding is deterministic token hashing; it is not a semantic embedding model
and no answer is generated. A Chroma collection is rebuilt in memory each invocation.
The four source-labelled snippets are curated paraphrases, not full document ingestion.

Optional paid generation: only after user approves provider and budget, set Codespaces
secrets or ignored root .env: LLM_PROVIDER=openai, LLM_MODEL, EMBEDDING_MODEL and
OPENAI_API_KEY. Choose accessible model IDs explicitly; no default paid model.
Run the same module with --generate only when authorized. This sends guideline snippets
and question to the configured provider. Keep actual telemetry out of this path.
Record exact provider/model IDs, resolved package versions, latency and usage in later
evaluation. An API key is not included in a ChatGPT subscription. No API calls performed
in this session. Local semantic embeddings or an accessible alternative provider can
replace this adapter if budget/access prevents paid use; match models across A/B/C.

Official implementation references:
- https://docs.langchain.com/oss/python/langgraph/graph-api
- https://docs.langchain.com/oss/python/integrations/vectorstores/chroma
- https://docs.langchain.com/oss/python/integrations/chat/openai

Acceptance gate: pip check succeeds; all infrastructure tests pass; expected source ID
and page appear in smoke output; no fabricated room values; record resolved versions.
Optional generation requires an actual successful provider request and human inspection.
Citation allow-list checks existence, not entailment. Retrieval relevance, injection
resistance and claims still need evaluation; no automatic safety or compliance verdict.
This conditional graph is infrastructure, not yet a full tool-selecting agent. Next build
read-only telemetry tools and bounded agent planning/checks, then matched baselines.

## Runtime verification record — 2026-11-30

User-provided Codespaces transcript: `No broken requirements found.`; `4 passed, 18 warnings in 1.32s`.
Python 3.14 indicated by venv paths. CLI retrieved SL2022-T2-PM25 then WHO2021-PM25, with `answer: null`, `llm_model: null`, `mode: evidence_only`, `embedding_mode: token_hash_smoke_only`.
Runtime smoke gate passed. Exact Python version, inspected dependency freeze and committed lock remain pending. Review freeze for credentials, direct URLs and nonportable local/editable references before committing. No semantic or research accuracy claims.

## Exact environment record — 2026-11-30

Python 3.14.2; langchain-core 1.8.5; langgraph 1.2.24; langchain-chroma 1.2.0; langchain-openai 1.8.5; chromadb 1.5.9.
User-generated `backend/requirements.lock.txt` has no matches for the grep screening pattern `@|://|^-e|file:`. Review the file and commit from Codespaces; remote verification pending. Python 3.14.2 supersedes the initial version recommendation for this particular tested environment. Fresh installation from the lock has not been tested.

## Phase 1 closure

Remote dependency lock verified at b204845a595354ad1ec5dd6d42b58c8213eb6e66: 109 pinned entries, core versions match prior transcript. Fresh reconstruction untested. Use existing Codespaces venv for Phase 2; for a future fresh environment use Python 3.14.2 and install backend/requirements.lock.txt then rerun checks.
