"""Synthetic hosted-path checks; no credentials or external HTTP."""
import json
import httpx
import pytest

from backend.app.ai.phase4_hosted import Dispatch, run_hosted_batch, validate_limits
from backend.app.ai.phase4_ledger import HostedLedger, MockLedger, PersistentLimits
from backend.app.ai.phase4_journal import HostedJournal, MockJournal
from backend.app.ai.phase4_runner import BudgetStop
from backend.app.ai.provider_check import CHAT_BASE, LLM
from backend.tests.test_phase4_comparison import binding


def limits(**kw):
    return PersistentLimits(**(dict(groq_rpm=30,nvidia_rpm=10,groq_rpd=1000,nvidia_rpd=144,
        groq_tpm_reservation=8000,groq_tpd_reservation=200000,groq_total=240,nvidia_total=144)|kw))


def request():
    return httpx.Request("POST",CHAT_BASE+"/chat/completions",json=dict(model=LLM,
        max_completion_tokens=1024,temperature=0,reasoning_effort="low",stream=False))


def response(req):
    name=json.loads(req.content).get("tools",[{"function":{"name":"submit_answer"}}])[0]["function"]["name"]
    return httpx.Response(200,json={"model":LLM,"usage":{"total_tokens":100},"choices":[{
        "finish_reason":"tool_calls","message":{"content":None,"tool_calls":[{
            "id":"test","type":"function","function":{"name":name,"arguments":json.dumps(
                {"answer":"Synthetic response","abstained":False,"evidence_ids":[]})}}]}}]})


def test_modes_separate(tmp_path):
    p=tmp_path/"hosted.sqlite"
    ledger=HostedLedger(p,limits())
    with pytest.raises(ValueError):
        MockLedger(p,limits())
    with pytest.raises(ValueError):
        MockJournal(ledger,"a"*64)


def test_reserve_before_send(tmp_path):
    ledger=HostedLedger(tmp_path/"h.sqlite",limits())
    def sender(provider,req):
        assert provider=="groq"
        assert ledger.summary()["records"][0]["status"]=="pending"
        return response(req)
    d=Dispatch(ledger,sender)
    assert d(request()).status_code==200
    assert ledger.summary()["hosted_requests"]==1


def test_failure_persists(tmp_path):
    p=tmp_path/"h.sqlite"
    ledger=HostedLedger(p,limits())
    d=Dispatch(ledger,lambda p,r:httpx.Response(429))
    with pytest.raises(BudgetStop):
        d(request())
    again=Dispatch(HostedLedger(p,limits()),lambda p,r:pytest.fail("retry"))
    with pytest.raises(BudgetStop):
        again(request())


def test_pacing_before_first_send(tmp_path):
    t=[0]
    ledger=HostedLedger(tmp_path/"h.sqlite",limits(groq_rpm=1),clock=lambda:t[0])
    d=Dispatch(ledger,lambda p,r:response(r),sleep=lambda n:t.__setitem__(0,t[0]+n))
    d(request())
    d(request())
    assert d.attempts==2 and d.pacing_seconds==61


def test_wrong_endpoint_no_send(tmp_path):
    ledger=HostedLedger(tmp_path/"h.sqlite",limits())
    d=Dispatch(ledger,lambda p,r:pytest.fail("dispatched"))
    with pytest.raises(BudgetStop):
        d(httpx.Request("POST","https://example.com"))
    assert ledger.summary()["hosted_requests"]==0


def test_no_claim_without_headroom(tmp_path):
    ledger=HostedLedger(tmp_path/"h.sqlite",limits(groq_tpd_reservation=7999,groq_tpm_reservation=4000))
    ledger.finish(ledger.reserve("groq",4000),success=True)
    j=HostedJournal(ledger,"a"*64)
    r=run_hosted_batch(j,lambda q,c:pytest.fail("binding"),lambda p,r:pytest.fail("send"),max_runs=1)
    assert r["attempted"]==0 and r["stop_reason"]=="groq_daily_run_headroom"


def test_integrated_synthetic_prefix(tmp_path):
    b=binding(tmp_path)
    ledger=HostedLedger(tmp_path/"h.sqlite",limits())
    j=HostedJournal(ledger,"a"*64)
    r=run_hosted_batch(j,lambda q,c:b,lambda p,r:response(r),max_runs=1)
    assert r["attempted"]==1 and r["hosted_requests"]==1
    assert r["outputs"][0]["execution_status"]=="completed"
    assert r["outputs"][0]["execution_environment"]=="hosted_http"
    assert HostedJournal(HostedLedger(ledger.path,limits()),"a"*64).next_index()==1


def test_public_ceiling():
    with pytest.raises(ValueError):
        validate_limits(limits(groq_tpm_reservation=8001))
