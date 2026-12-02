"""Phase 4A A/B software tests: synthetic fixtures and mock HTTP only."""
import json

import httpx
import pytest

from backend.app.ai.phase3a import Request
from backend.app.ai.phase4_binding import bind_evaluation
from backend.app.ai.phase4_baselines import run_baseline
from backend.app.ai.provider_check import CHAT_BASE, EMBED_BASE, DIM, EMBED, LLM
from backend.tests.test_phase4_binding import fixture, pin


def bind(tmp_path, condition="full", stratum="numeric_shared"):
    case, p, _, _ = fixture(tmp_path, condition, stratum)
    return bind_evaluation(tmp_path, condition, case, pin(p))


def execute(system, binding, request, proposal=None, http_error=False, bad_vector=False):
    seen = []

    def mock(req):
        data = json.loads(req.content)
        seen.append((str(req.url), data))
        if str(req.url) == EMBED_BASE + "/embeddings":
            assert data["model"] == EMBED and data["dimensions"] == DIM
            rows = []
            for i, _ in enumerate(data["input"]):
                v = [0.0] * DIM
                v[i] = 1.0
                rows.append({"index": i, "embedding": v[:-1] if bad_vector else v})
            return httpx.Response(200, json={"model": EMBED, "data": rows})
        assert str(req.url) == CHAT_BASE + "/chat/completions"
        assert data["model"] == LLM and data["temperature"] == 0
        assert data["reasoning_effort"] == "low" and data["max_completion_tokens"] == 1024
        assert data["tools"][0]["function"]["name"] == "submit_answer"
        if http_error:
            return httpx.Response(429, json={"error": "mock quota"})
        supplied = json.loads(data["messages"][1]["content"])
        answer = proposal if proposal is not None else {
            "answer": "Synthetic mock response",
            "evidence_ids": supplied["available_evidence_ids"], "abstained": False}
        call = {"id": "mock", "type": "function",
                "function": {"name": "submit_answer", "arguments": json.dumps(answer)}}
        return httpx.Response(200, json={"model": LLM, "choices": [{
            "finish_reason": "tool_calls", "message": {"content": None, "tool_calls": [call]}}]})

    with httpx.Client(transport=httpx.MockTransport(mock)) as nv, \
         httpx.Client(transport=httpx.MockTransport(mock)) as gr:
        result = run_baseline(system, binding, request, nv, gr)
    assert result["provider_attempts"] == len(seen)
    assert result["scientific_evaluation"] is False
    assert result["end_to_end_seconds"] >= 0
    return result, seen


def payload(seen):
    return json.loads(seen[-1][1]["messages"][1]["content"])


@pytest.mark.parametrize("condition", ["full", "reduced"])
def test_a_latest(tmp_path, condition):
    b = bind(tmp_path, condition, "masked_latest")
    r, seen = execute("A", b, Request("latest", "co2"))
    assert len(seen) == 1 and r["execution_status"] == "completed"
    assert r["tool_trace"] == ["latest"] and not r["retrieved_ids"]
    supplied = payload(seen)
    assert supplied["evidence"]["latest"]["value"] == (20.0 if condition == "full" else None)
    if condition == "reduced":
        assert supplied["available_evidence_ids"] == []
        assert not (tmp_path / "full").exists()
    assert "answer" not in supplied and "gold" not in supplied


def test_b_numeric_same_as_a(tmp_path):
    b = bind(tmp_path)
    req = Request("window", "temperature")
    a, a_seen = execute("A", b, req)
    r, seen = execute("B", b, req)
    assert len(seen) == 1 and r["execution_status"] == "completed"
    assert payload(seen) == payload(a_seen)
    assert seen[0][1]["messages"][0] == a_seen[0][1]["messages"][0]
    assert r["evidence"]["window"]["mean"] == 20.0


def test_a_guideline_no_retrieval(tmp_path):
    b = bind(tmp_path)
    r, seen = execute("A", b, Request("guideline", "pm25", 24))
    assert len(seen) == 1 and payload(seen)["evidence"] == {}
    assert r["retrieved_ids"] == [] and r["embedding_model"] is None


@pytest.mark.parametrize("metric", ["pm25", "co2"])
def test_b_raw_guideline_even_mismatch(tmp_path, metric):
    b = bind(tmp_path)
    r, seen = execute("B", b, Request("guideline", metric, 24))
    assert len(seen) == 3 and r["execution_status"] == "completed"
    assert [d[1].get("input_type") for d in seen] == ["passage", "query", None]
    assert len(r["retrieved_ids"]) == 2 and r["embedding_model"] == EMBED
    assert "SL2022-T2-PM25" in r["retrieved_ids"]
    assert r["retrieved_ids"] == [d["id"] for d in payload(seen)["evidence"]["guidelines"]]


def test_b_assessment_gap_no_partial_values(tmp_path):
    b = bind(tmp_path, stratum="assessment24")
    r, seen = execute("B", b, Request("assessment", "pm25", 24))
    assert len(seen) == 3
    e = payload(seen)["evidence"]["window"]
    assert e["status"] == "insufficient" and e["valid_count"] == 287
    assert e["mean"] is None and e["min"] is None and e["max"] is None
    assert "evidence_ids" not in e
    assert not any(i.startswith("telemetry:") for i in r["available_evidence_ids"])


@pytest.mark.parametrize("bad", [
    {"answer": "", "evidence_ids": [], "abstained": False},
    {"answer": 20, "evidence_ids": [], "abstained": False},
    {"answer": "x", "evidence_ids": [1], "abstained": False},
    {"answer": "x", "evidence_ids": [], "abstained": "false"},
    {"answer": "x", "evidence_ids": [], "abstained": False, "extra": 1},
])
def test_malformed_not_scored_as_abstention(tmp_path, bad):
    r, seen = execute("A", bind(tmp_path), Request("window", "temperature"), proposal=bad)
    assert r["execution_status"] == "failed" and r["failure_stage"] == "generation"
    assert r["abstained"] is None and r["model_text"] is None and len(seen) == 1


def test_unsupported_claim_and_citations_preserved(tmp_path):
    text = "Unsupported synthetic claim"
    r, _ = execute("A", bind(tmp_path), Request("window", "temperature"), proposal={
        "answer": text, "evidence_ids": ["fake", "fake"], "abstained": False})
    assert r["execution_status"] == "completed" and r["answer"] == text
    assert r["unknown_evidence_ids"] == ["fake"] and r["duplicate_citations"]


def test_http_failure_not_abstention(tmp_path):
    r, seen = execute("A", bind(tmp_path), Request("window", "temperature"), http_error=True)
    assert len(seen) == 1 and r["execution_status"] == "failed" and r["abstained"] is None
    assert r["provider_audit"][0]["http_status"] == 429


def test_retrieval_failure_no_generation(tmp_path):
    r, seen = execute("B", bind(tmp_path), Request("guideline", "pm25", 24), bad_vector=True)
    assert len(seen) == 1 and r["failure_stage"] == "retrieval" and r["abstained"] is None


def test_invalid_request_before_calls(tmp_path):
    b = bind(tmp_path)
    with pytest.raises(ValueError):
        run_baseline("A", b, Request("window", "co2"), None, None)


def test_invalid_system_before_calls(tmp_path):
    with pytest.raises(ValueError):
        run_baseline("C", bind(tmp_path), Request("window", "temperature"), None, None)


def test_abstention_text_retained(tmp_path):
    b = bind(tmp_path, "reduced", "masked_latest")
    r, seen = execute("A", b, Request("latest", "co2"), proposal={
        "answer": "No measurement available.", "evidence_ids": [], "abstained": True})
    assert r["execution_status"] == "completed" and r["abstained"] is True
    assert r["answer"] is None and r["model_text"] == "No measurement available."
    assert len(seen) == 1
