"""Quota guard and integrated mock schedule, without hosted requests."""
import json
import httpx
import pytest
from backend.app.ai.phase4_runner import Guard, Limits, BudgetStop, upper_bounds, run_mock_experiment
from backend.app.ai.provider_check import CHAT_BASE, LLM
from backend.tests.test_phase4_comparison import binding


def limits(**kw):
    return Limits(**(dict(groq_requests=4,nvidia_requests=4,groq_rpm=4,nvidia_rpm=4,
                         groq_token_reservation=100000) | kw))


def req():
    return httpx.Request("POST", CHAT_BASE+"/chat/completions",
                         json={"model":LLM,"max_completion_tokens":1024})


def ok(_):
    return httpx.Response(200)


def test_upper_bounds():
    assert upper_bounds() == {"groq":240,"nvidia":144}


def test_request_cap():
    guard = Guard(limits(groq_requests=1))
    guard.request(ok,req())
    with pytest.raises(BudgetStop):
        guard.request(ok,req())
    assert guard.counts["groq"] == 1


def test_rolling_window():
    t = [0]
    guard = Guard(limits(groq_rpm=1),clock=lambda:t[0])
    guard.request(ok,req())
    t[0]=60
    guard.request(ok,req())
    with pytest.raises(BudgetStop):
        guard.request(ok,req())


def test_reservation_before_dispatch():
    guard = Guard(limits(groq_token_reservation=1))
    with pytest.raises(BudgetStop):
        guard.request(lambda _:pytest.fail("dispatched"),req())
    assert guard.counts["groq"] == 0


def test_http_stop_no_retry():
    guard = Guard(limits())
    guard.request(lambda _:httpx.Response(429),req())
    with pytest.raises(BudgetStop):
        guard.request(lambda _:pytest.fail("retried"),req())
    assert guard.counts["groq"] == 1


def test_wrong_endpoint():
    guard = Guard(limits())
    with pytest.raises(BudgetStop):
        guard.request(ok,httpx.Request("POST","https://example.com"))


def test_integrated_prefix(tmp_path):
    b = binding(tmp_path)
    def handler(identity):
        def respond(request):
            data = json.loads(request.content)
            name = data["tools"][0]["function"]["name"]
            args = {"answer":"Synthetic response","abstained":False,"evidence_ids":[]}
            return httpx.Response(200,json={"model":LLM,"choices":[{
                "finish_reason":"tool_calls","message":{"content":None,"tool_calls":[{
                    "id":"mock","type":"function","function":{"name":name,"arguments":json.dumps(args)}}]}}]})
        return respond
    result = run_mock_experiment(limits(),lambda q,c:b,handler,max_runs=1)
    assert result["attempted"] == 1 and result["unrun"] == 179
    assert result["outputs"][0]["execution_status"] == "completed"
    assert result["mock_requests"] == {"groq":1} and result["hosted_requests"] == 0


def test_integrated_stop(tmp_path):
    b = binding(tmp_path)
    result = run_mock_experiment(limits(),lambda q,c:b,
        lambda identity:lambda request:httpx.Response(429),max_runs=3)
    assert result["attempted"] == 1 and result["stop_reason"] == "http_429"
    assert result["outputs"][0]["execution_status"] == "failed"
