"""Synthetic-only journal and restart tests."""
import json
import httpx
import pytest

from backend.app.ai.phase4_comparison import schedule
from backend.app.ai.phase4_journal import MockJournal
from backend.app.ai.phase4_ledger import MockLedger
from backend.app.ai.phase4_runner import BudgetStop, run_mock_experiment
from backend.app.ai.provider_check import LLM
from backend.tests.test_phase4_comparison import binding
from backend.tests.test_phase4_ledger import limits
from backend.tests.test_phase4_runner import limits as session_limits

PIN="a"*64


def create(tmp_path, **kw):
    return MockJournal(MockLedger(tmp_path/"journal.sqlite",limits(**kw)),PIN)


def result(identity, **kw):
    q,c,s=identity
    return dict(question_id=q,condition=c,system=s,execution_status="completed",
                abstained=False,execution_environment="mock_http_only",
                scientific_evaluation=False,hosted_requests=0)|kw


def test_empty(tmp_path):
    j=create(tmp_path)
    assert j.next_index()==0 and j.snapshot()["unrun"]==180


def test_resume_after_terminal(tmp_path):
    j=create(tmp_path)
    i=j.claim(schedule()[0])
    j.finish(i,result(schedule()[0]))
    other=create(tmp_path)
    assert other.next_index()==1
    assert other.snapshot()["outputs"]==[result(schedule()[0])]


def test_out_of_order(tmp_path):
    with pytest.raises(ValueError,match="next"):
        create(tmp_path).claim(schedule()[1])


def test_pending_survives(tmp_path):
    create(tmp_path).claim(schedule()[0])
    j=create(tmp_path)
    with pytest.raises(BudgetStop,match="unresolved_run"):
        j.next_index()
    assert j.snapshot()["execution_counts"]["pending"]==1


def test_duplicate_finalize(tmp_path):
    j=create(tmp_path)
    i=j.claim(schedule()[0])
    j.finish(i,result(schedule()[0]))
    with pytest.raises(ValueError,match="finalized"):
        j.finish(i,result(schedule()[0]))


def test_identity_mismatch(tmp_path):
    j=create(tmp_path)
    i=j.claim(schedule()[0])
    with pytest.raises(ValueError,match="identity"):
        j.finish(i,result(schedule()[1]))


def test_hosted_record_rejected(tmp_path):
    j=create(tmp_path)
    i=j.claim(schedule()[0])
    with pytest.raises(ValueError):
        j.finish(i,result(schedule()[0],hosted_requests=1))


def test_pin_mismatch(tmp_path):
    j=create(tmp_path)
    with pytest.raises(ValueError,match="pin"):
        MockJournal(j.ledger,"b"*64)


def test_failed_not_retried(tmp_path):
    j=create(tmp_path)
    i=j.claim(schedule()[0])
    j.finish(i,result(schedule()[0],execution_status="failed",abstained=None))
    assert j.next_index()==1 and j.snapshot()["execution_counts"]["failed"]==1


def handler(identity):
    def respond(request):
        data=json.loads(request.content)
        name=data["tools"][0]["function"]["name"]
        args={"answer":"Synthetic answer","abstained":False,"evidence_ids":[]}
        return httpx.Response(200,json={"model":LLM,"choices":[{
            "finish_reason":"tool_calls","message":{"content":None,"tool_calls":[{
                "id":"mock","type":"function","function":{"name":name,"arguments":json.dumps(args)}}]}}]})
    return respond


def test_integrated_resume(tmp_path):
    settings=dict(groq_tpm_reservation=100000,groq_tpd_reservation=100000)
    j=create(tmp_path,**settings)
    b=binding(tmp_path)
    seen=[]
    def factory(identity):
        seen.append(identity)
        return handler(identity)
    first=run_mock_experiment(session_limits(),lambda q,c:b,factory,max_runs=1,
                              ledger=j.ledger,journal=j)
    assert first["attempted"]==1
    j=create(tmp_path,**settings)
    second=run_mock_experiment(session_limits(),lambda q,c:b,factory,max_runs=1,
                               ledger=j.ledger,journal=j)
    assert seen==list(schedule()[:2])
    assert second["attempted"]==2 and second["unrun"]==178
    assert second["execution_counts"]["completed"]==2
    assert second["session_attempted"]==1


def test_integration_requires_shared_ledger(tmp_path):
    j=create(tmp_path)
    other=MockLedger(tmp_path/"other.sqlite",limits())
    with pytest.raises(ValueError,match="shared"):
        run_mock_experiment(session_limits(),None,None,ledger=other,journal=j)


def test_integration_provider_failure_retained(tmp_path):
    j=create(tmp_path,groq_tpm_reservation=100000,groq_tpd_reservation=100000)
    b=binding(tmp_path)
    r=run_mock_experiment(session_limits(),lambda q,c:b,
        lambda identity:lambda request:httpx.Response(429),max_runs=2,
        ledger=j.ledger,journal=j)
    assert r["attempted"]==1 and r["execution_counts"]["failed"]==1
    with pytest.raises(BudgetStop,match="failed_request"):
        j.claim(schedule()[1])
