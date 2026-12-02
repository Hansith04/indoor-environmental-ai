"""Phase 4A common comparison contract, MOCK execution only.

No CLI, credentials, real transport or held-out execution entry point. A later
runner must pin the final protocol and enforce free-tier and execution budgets.
"""
import json
import time
from dataclasses import dataclass

import httpx

from backend.app.ai.phase3a import Request, build_graph
from backend.app.ai.phase3b import AuditedClient, generate, planner
from backend.app.ai.phase4_baselines import run_baseline
from backend.app.ai.phase4_binding import EvaluationBinding, validate_case_request
from backend.app.ai.provider_check import EMBED, LLM, NvidiaEmbeddings
from backend.app.retrieval.seed import SEED, build_store

SYSTEMS = ("A", "B", "C")
CONDITIONS = ("full", "reduced")
PREPARATION_PIN = "5f1779ba4ae569f7bdd3983169da78b10e70872c8ed2229f92b41b6e2a22e580"


@dataclass(frozen=True)
class Question:
    id: str
    category: str
    case_id: str
    request: Request


def registry():
    """Fixed structured IDs; no gold values, source timestamps or expected answers."""
    questions = []
    definitions = (
        ("OL", "olivetti", "temperature", "co2",
         (("pm25", 24, "sl"), ("pm10", 8, "sl")),
         (("co2", 24, "sl"), ("co2", 24, "who"))),
        ("TU", "turing", "humidity", "pm25",
         (("pm10", 24, "sl"), ("pm25", 24, "who")),
         (("temperature", 1, "sl"), ("humidity", 1, "who"))),
        ("VN", "von_neumann", "temperature", "pm10",
         (("pm10", 24, "who"), ("pm25", 24, "sl")),
         (("pm25", 8, "sl"), ("pm10", 8, "who"))),
    )
    for prefix, room, shared, pollutant, supported, mismatch in definitions:
        rows = [
            ("N1", "numerical", "numeric_shared", Request("window", shared)),
            ("N2", "numerical", "numeric_pollutant", Request("window", pollutant)),
            ("C1", "combined", "assessment24", Request("assessment", "pm25", 24)),
            ("C2", "combined", "assessment8", Request("assessment", "pm10", 8)),
            ("M1", "missing_stale", "masked_latest", Request("latest", pollutant)),
            ("M2", "missing_stale", "stale_latest", Request("latest", shared)),
        ]
        for label, category, items in (("G", "guideline", supported), ("X", "mismatch", mismatch)):
            for i, (metric, hours, authority) in enumerate(items, 1):
                rows.append((label+str(i), category, "numeric_shared",
                             Request("guideline", metric, hours, authority)))
        questions.extend(Question(prefix+"-"+suffix, category, room+"--"+stratum, req)
                         for suffix, category, stratum, req in rows)
    return tuple(questions)


def schedule():
    """One repetition; rotate A/B/C order across pairs to reduce fixed-order effects."""
    result = []
    for i, question in enumerate(registry()):
        for j, condition in enumerate(CONDITIONS):
            offset = (i*2+j) % 3
            for system in SYSTEMS[offset:]+SYSTEMS[:offset]:
                result.append((question.id, condition, system))
    return tuple(result)


def _run_agent(binding, request, nvidia_client, groq_client):
    """Reuse accepted C graph, planner and canonical generator; instrument retrieval."""
    audit, ranking = [], []
    nv = AuditedClient(nvidia_client, "nvidia", audit)
    gr = AuditedClient(groq_client, "groq", audit)
    corpus = {d["id"]: d for d in json.loads(SEED.read_text(encoding="utf-8"))}
    store = None
    retrieval_attempted = False

    def retrieve(query):
        nonlocal store, retrieval_attempted
        retrieval_attempted = True
        if store is None:
            store = build_store(NvidiaEmbeddings(nv))
        docs = store.similarity_search(query, k=2)
        ranking.extend(d.metadata.get("id") for d in docs)
        return docs

    result = build_graph(binding, request, retrieve, corpus,
                         planner=lambda r: planner(gr, r)).invoke({})["result"]
    reasons = result["reasons"]
    failures = {"invalid_tool_plan": "planning", "tool_execution_failed": "tools"}
    stage = next((failures[r] for r in reasons if r in failures), None)
    answer, cited = None, []
    if not result["abstained"] and stage is None:
        try:
            answer, cited = generate(gr, result)
        except Exception:
            stage = "generation"
            reasons.append("invalid_or_failed_generation")
    result.update(
        system="C", mode="phase4_agent_adapter", scientific_evaluation=False,
        execution_status="failed" if stage else "completed",
        failure_stage=stage, failure_type="RejectedOrFailed" if stage else None,
        abstained=None if stage else result["abstained"],
        answer=answer, model_text=answer, cited_evidence_ids=cited,
        retrieved_ids=ranking, retrieval_attempted=retrieval_attempted,
        accepted_guideline_ids=[d["id"] for d in result["evidence"].get("guidelines", [])],
        unknown_evidence_ids=[], duplicate_citations=False,
        llm_model=LLM if answer is not None else None,
        embedding_model=EMBED if nv.count else None,
        provider_audit=audit, provider_attempts=len(audit),
        limitations="Historical replay; arithmetic sample summaries only; no live, compliance or safety verdict.",
    )
    return result


def run_mock_case(question_id, condition, system, binding, handler):
    """ONLY MockTransport: no live API requests, no automatic file access or output."""
    if system not in SYSTEMS or condition not in CONDITIONS:
        raise ValueError("Unknown system or condition")
    match = [q for q in registry() if q.id == question_id]
    if len(match) != 1:
        raise ValueError("Unknown question ID")
    q = match[0]
    if (not isinstance(binding, EvaluationBinding) or binding.case_id != q.case_id
            or binding.condition != condition):
        raise ValueError("Question/binding mismatch")
    validate_case_request(binding, q.request)
    with httpx.Client(transport=httpx.MockTransport(handler), trust_env=False) as nv, \
         httpx.Client(transport=httpx.MockTransport(handler), trust_env=False) as gr:
        started = time.perf_counter()
        if system == "C":
            result = _run_agent(binding, q.request, nv, gr)
        else:
            result = run_baseline(system, binding, q.request, nv, gr)
            result["retrieval_attempted"] = any(e["provider"] == "nvidia" for e in result["provider_audit"])
            result["accepted_guideline_ids"] = None  # No C-style gate in A/B.
        result["end_to_end_seconds"] = round(time.perf_counter()-started, 6)
    result.update(question_id=q.id, category=q.category, condition=condition,
                  scientific_evaluation=False, execution_environment="mock_http_only",
                  hosted_requests=0, repetition=1)
    return result
