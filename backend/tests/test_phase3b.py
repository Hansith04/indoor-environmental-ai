"""Synthetic fixtures and HTTP mocks only; no hosted requests."""
import json

import httpx
import pytest

from backend.app.ai.phase3a import Request
from backend.app.ai.phase3b import run_phase3b
from backend.app.ai.provider_check import CHAT_BASE, EMBED_BASE, DIM, EMBED, LLM
from backend.tests.test_phase3a import bindings


def execute(bindings, condition, request, plan=None, change=None, bad_vector=False):
    seen = []

    def mock(req):
        data = json.loads(req.content)
        seen.append((str(req.url), data))
        if str(req.url) == EMBED_BASE + "/embeddings":
            assert data["model"] == EMBED and data["dimensions"] == DIM
            rows = []
            for i, _ in enumerate(data["input"]):
                vector = [0.0] * DIM
                vector[i] = 1.0
                rows.append({"index": i, "embedding": vector[:-1] if bad_vector else vector})
            return httpx.Response(200, json={"model": EMBED, "data": rows})
        assert str(req.url) == CHAT_BASE + "/chat/completions"
        assert data["model"] == LLM and data["tool_choice"] == "required"
        name = data["tools"][0]["function"]["name"]
        supplied = json.loads(data["messages"][1]["content"])
        args = ({"tools": plan if plan is not None else {
            "latest": ["latest"], "window": ["window"], "guideline": ["guidelines"],
            "assessment": ["guidelines", "window"]}[request.intent]}
            if name == "select_tools" else supplied)
        call = {"id": "mock-id", "type": "function",
                "function": {"name": name, "arguments": json.dumps(args)}}
        body = {"model": LLM, "choices": [{"finish_reason": "tool_calls",
                 "message": {"content": None, "tool_calls": [call]}}]}
        if change:
            change(name, body)
        return httpx.Response(200, json=body)

    with httpx.Client(transport=httpx.MockTransport(mock)) as nv, \
         httpx.Client(transport=httpx.MockTransport(mock)) as gr:
        result = run_phase3b(bindings[condition], request, nv, gr)
    assert result["provider_attempts"] == len(seen)
    return result, seen


def test_mock_semantic_and_generation(bindings):
    result, seen = execute(bindings, "reduced", Request("guideline", "pm25", 24))
    assert not result["abstained"]
    assert result["cited_evidence_ids"] == ["SL2022-T2-PM25"]
    assert "50 micrograms" in result["answer"]
    assert [r[1].get("input_type") for r in seen] == [None, "passage", "query", None]
    assert result["llm_model"] == LLM
    assert result["scientific_evaluation"] is False


@pytest.mark.parametrize("intent", ["latest", "window"])
def test_mock_numeric_generation(bindings, intent):
    result, seen = execute(bindings, "full", Request(intent, "temperature"))
    assert not result["abstained"] and len(seen) == 2
    assert result["cited_evidence_ids"] == result["available_evidence_ids"]
    assert ("32.0" if intent == "latest" else "26.5") in result["answer"]


@pytest.mark.parametrize("metric", ["pm25", "co2"])
def test_reduced_never_sends_withheld_data(bindings, metric):
    result, seen = execute(bindings, "reduced", Request("latest", metric))
    assert result["abstained"] and result["answer"] is None and len(seen) == 1
    assert result["available_evidence_ids"] == []
    assert result["evidence"]["latest"]["value"] is None
    assert json.loads(seen[0][1]["messages"][1]["content"]) == {
        "intent": "latest", "metric": metric, "hours": 1, "authority": "sl"}


@pytest.mark.parametrize("plan", [[], ["latest", "latest"], ["window"], ["sql"],
                                  [{"name": "latest", "room": "full"}]])
def test_invalid_plan_fails_closed(bindings, plan):
    result, seen = execute(bindings, "reduced", Request("latest", "temperature"), plan=plan)
    assert result["abstained"] and result["tool_trace"] == [] and len(seen) == 1
    assert result["answer"] is None


def test_bad_embedding_fails_closed(bindings):
    result, seen = execute(bindings, "full", Request("guideline", "pm25", 24), bad_vector=True)
    assert result["abstained"] and result["answer"] is None and len(seen) == 2


def test_assessment_gate_prevents_generation(bindings):
    result, seen = execute(bindings, "full", Request("assessment", "pm25", 24))
    assert result["abstained"] and result["answer"] is None and len(seen) == 3
    assert "outside_development_slice" in result["reasons"]
    assert "regulatory_or_safety_assessment_not_validated" in result["reasons"]


@pytest.mark.parametrize("mutation", ["claim", "citation", "extra", "duplicate", "model", "finish"])
def test_invalid_generation(bindings, mutation):
    def change(name, body):
        if name != "submit_answer":
            return
        choice = body["choices"][0]
        call = choice["message"]["tool_calls"][0]
        args = json.loads(call["function"]["arguments"])
        if mutation == "claim":
            args["answer"] += " Safe."
        elif mutation == "citation":
            args["evidence_ids"] = ["fake"]
        elif mutation == "extra":
            args["room"] = "full"
        elif mutation == "model":
            body["model"] = "other-model"
        elif mutation == "finish":
            choice["finish_reason"] = "length"
        call["function"]["arguments"] = json.dumps(args)
        if mutation == "duplicate":
            call["function"]["arguments"] = '{"answer":"x","answer":"y","evidence_ids":[]}'
    result, seen = execute(bindings, "full", Request("latest", "temperature"), change=change)
    assert result["abstained"] and result["answer"] is None and len(seen) == 2
    assert result["cited_evidence_ids"] == []
    assert "invalid_or_failed_generation" in result["reasons"]


def test_provider_http_failure(bindings):
    def unavailable(req):
        return httpx.Response(429, json={"error": "mock limit"})
    with httpx.Client(transport=httpx.MockTransport(unavailable)) as c:
        result = run_phase3b(bindings["reduced"], Request("latest", "temperature"), c, c)
    assert result["abstained"] and result["provider_attempts"] == 1
    assert result["provider_audit"][0]["http_status"] == 429
    assert result["tool_trace"] == []
