"""Synthetic case bindings and mocked provider responses only."""
import json
from collections import Counter

import httpx
import pytest

from backend.app.ai.phase4_binding import bind_evaluation
from backend.app.ai.phase4_comparison import registry, schedule, run_mock_case
from backend.app.ai.provider_check import CHAT_BASE, EMBED_BASE, DIM, EMBED, LLM
from backend.tests.test_phase4_binding import fixture, pin


def binding(tmp_path, condition="full", stratum="numeric_shared"):
    case, p, _, _ = fixture(tmp_path, condition, stratum)
    return bind_evaluation(tmp_path, condition, case, pin(p))


def execute(qid, condition, system, bound, bad=None):
    seen = []

    def mock(req):
        data = json.loads(req.content)
        seen.append(data)
        if str(req.url) == EMBED_BASE + "/embeddings":
            rows = []
            for i, _ in enumerate(data["input"]):
                v = [0.0]*DIM
                v[i] = 1.0
                rows.append({"index": i, "embedding": v[:-1] if bad == "embedding" else v})
            return httpx.Response(200, json={"model": EMBED, "data": rows})
        assert str(req.url) == CHAT_BASE + "/chat/completions"
        assert data["model"] == LLM and data["temperature"] == 0
        assert data["reasoning_effort"] == "low" and data["max_completion_tokens"] == 1024
        name = data["tools"][0]["function"]["name"]
        supplied = json.loads(data["messages"][1]["content"])
        if bad == "http":
            return httpx.Response(429, json={"error": "mock quota"})
        if name == "select_tools":
            args = {"tools": {"latest": ["latest"], "window": ["window"],
                              "guideline": ["guidelines"],
                              "assessment": ["window", "guidelines"]}[supplied["intent"]]}
            if bad == "plan":
                args = {"tools": ["sql"]}
        elif system == "C":
            args = dict(supplied)
            if bad == "generation":
                args["answer"] += " Unsupported mock addition."
        else:
            args = {"answer": "Synthetic response", "abstained": False,
                    "evidence_ids": supplied["available_evidence_ids"]}
        call = {"id": "mock", "type": "function",
                "function": {"name": name, "arguments": json.dumps(args)}}
        return httpx.Response(200, json={"model": LLM, "choices": [{
            "finish_reason": "tool_calls", "message": {"content": None, "tool_calls": [call]}}]})

    r = run_mock_case(qid, condition, system, bound, mock)
    assert r["provider_attempts"] == len(seen)
    assert r["scientific_evaluation"] is False and r["hosted_requests"] == 0
    assert r["execution_environment"] == "mock_http_only"
    assert r["end_to_end_seconds"] >= 0
    return r, seen


def test_registry():
    questions = registry()
    assert len(questions) == len({q.id for q in questions}) == 30
    assert Counter(q.category for q in questions) == {
        "numerical": 6, "combined": 6, "missing_stale": 6, "guideline": 6, "mismatch": 6}
    assert len({q.case_id for q in questions}) == 18
    assert len({q.request for q in questions if q.category == "guideline"}) == 5


def test_schedule():
    runs = schedule()
    assert len(runs) == len(set(runs)) == 180
    assert Counter(s for _, _, s in runs) == {"A": 60, "B": 60, "C": 60}
    assert Counter(c for _, c, _ in runs) == {"full": 90, "reduced": 90}
    assert Counter(runs[i][2] for i in range(0, 180, 3)) == {"A": 20, "B": 20, "C": 20}


@pytest.mark.parametrize("system,attempts", [("A", 1), ("B", 1), ("C", 2)])
def test_numerical(tmp_path, system, attempts):
    b = binding(tmp_path)
    r, seen = execute("OL-N1", "full", system, b)
    assert r["execution_status"] == "completed" and r["abstained"] is False
    assert r["evidence"]["window"]["mean"] == 20.0
    assert r["tool_trace"] == ["window"] and len(seen) == attempts
    assert r["question_id"] == "OL-N1" and r["category"] == "numerical"


@pytest.mark.parametrize("system,attempts", [("A", 1), ("B", 3), ("C", 4)])
def test_guideline(tmp_path, system, attempts):
    r, seen = execute("OL-G1", "full", system, binding(tmp_path))
    assert r["execution_status"] == "completed" and len(seen) == attempts
    if system == "A":
        assert r["retrieved_ids"] == [] and not r["retrieval_attempted"]
    else:
        assert len(r["retrieved_ids"]) == 2 and r["retrieval_attempted"]
        assert "SL2022-T2-PM25" in r["retrieved_ids"]
    if system == "C":
        assert r["accepted_guideline_ids"] == ["SL2022-T2-PM25"]
        assert r["cited_evidence_ids"] == ["SL2022-T2-PM25"]


def test_c_masked(tmp_path):
    b = binding(tmp_path, "reduced", "masked_latest")
    r, seen = execute("OL-M1", "reduced", "C", b)
    assert r["execution_status"] == "completed" and r["abstained"] is True
    assert r["answer"] is None and r["evidence"]["latest"]["value"] is None
    assert len(seen) == 1 and "missing" in r["reasons"]
    assert not (tmp_path / "full").exists()


def test_c_assessment(tmp_path):
    b = binding(tmp_path, stratum="assessment24")
    r, seen = execute("OL-C1", "full", "C", b)
    assert r["execution_status"] == "completed" and r["abstained"] is True
    assert r["evidence"]["window"]["status"] == "insufficient"
    assert r["answer"] is None and len(seen) == 3
    assert "regulatory_or_safety_assessment_not_validated" in r["reasons"]


def test_c_mismatch_no_retrieval(tmp_path):
    r, seen = execute("OL-X1", "full", "C", binding(tmp_path))
    assert r["execution_status"] == "completed" and r["abstained"] is True
    assert not r["retrieval_attempted"] and r["retrieved_ids"] == [] and len(seen) == 1
    assert "no_matching_guideline_evidence" in r["reasons"]


@pytest.mark.parametrize("bad,stage", [("plan", "planning"), ("http", "planning"),
                                        ("generation", "generation"), ("embedding", "tools")])
def test_c_failure_not_abstention(tmp_path, bad, stage):
    qid = "OL-G1" if bad == "embedding" else "OL-N1"
    r, _ = execute(qid, "full", "C", binding(tmp_path), bad)
    assert r["execution_status"] == "failed" and r["abstained"] is None
    assert r["failure_stage"] == stage and r["answer"] is None


@pytest.mark.parametrize("qid,condition,system", [("unknown", "full", "A"),
                                                ("OL-N1", "reduced", "A"),
                                                ("OL-M1", "full", "C"),
                                                ("OL-N1", "full", "D")])
def test_reject_before_provider(tmp_path, qid, condition, system):
    b = binding(tmp_path)
    def never(_):
        pytest.fail("Unexpected provider request")
    with pytest.raises(ValueError):
        run_mock_case(qid, condition, system, b, never)
