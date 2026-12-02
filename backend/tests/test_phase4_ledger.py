"""Persistent mock accounting tests; no held-out data or providers."""
import pytest
from backend.app.ai.phase4_ledger import MockLedger, PersistentLimits
from backend.app.ai.phase4_runner import BudgetStop


def limits(**kw):
    return PersistentLimits(**(dict(groq_rpm=2,nvidia_rpm=2,groq_rpd=3,nvidia_rpd=3,
        groq_tpm_reservation=100,groq_tpd_reservation=200,groq_total=5,nvidia_total=5)|kw))


def charge(ledger, provider="groq", amount=20):
    i = ledger.reserve(provider,amount)
    ledger.finish(i,success=True)


def test_persistence(tmp_path):
    p=tmp_path/"test.sqlite"
    charge(MockLedger(p,limits()))
    l=MockLedger(p,limits())
    assert l.summary()["records"]==[dict(provider="groq",status="ok",count=1,reservation=20)]


def test_rolling_minute(tmp_path):
    t=[100]
    l=MockLedger(tmp_path/"test.sqlite",limits(groq_rpm=1),clock=lambda:t[0])
    charge(l)
    with pytest.raises(BudgetStop,match="rpm"):
        charge(l)
    t[0]+=60
    charge(l)


def test_rolling_day(tmp_path):
    t=[100]
    l=MockLedger(tmp_path/"test.sqlite",limits(groq_rpd=1),clock=lambda:t[0])
    charge(l)
    t[0]+=60
    with pytest.raises(BudgetStop,match="rpd"):
        charge(l)
    t[0]+=86340
    charge(l)


def test_total_across_days(tmp_path):
    t=[100]
    l=MockLedger(tmp_path/"test.sqlite",limits(groq_total=1),clock=lambda:t[0])
    charge(l)
    t[0]+=86400
    with pytest.raises(BudgetStop,match="total"):
        charge(l)


def test_token_minute(tmp_path):
    l=MockLedger(tmp_path/"test.sqlite",limits())
    charge(l,amount=60)
    with pytest.raises(BudgetStop,match="tpm"):
        charge(l,amount=41)


def test_token_day(tmp_path):
    t=[100]
    l=MockLedger(tmp_path/"test.sqlite",limits(groq_tpd_reservation=100),clock=lambda:t[0])
    charge(l,amount=60)
    t[0]+=60
    with pytest.raises(BudgetStop,match="tpd"):
        charge(l,amount=41)


def test_pending_survives_restart(tmp_path):
    p=tmp_path/"test.sqlite"
    MockLedger(p,limits()).reserve("groq",20)
    l=MockLedger(p,limits())
    with pytest.raises(BudgetStop,match="unresolved"):
        l.reserve("nvidia")
    assert l.summary()["records"][0]["status"]=="pending"


def test_failed_survives_restart(tmp_path):
    p=tmp_path/"test.sqlite"
    l=MockLedger(p,limits())
    l.finish(l.reserve("groq",20),success=False)
    with pytest.raises(BudgetStop,match="failed"):
        MockLedger(p,limits()).reserve("groq",20)


def test_no_double_finalize(tmp_path):
    l=MockLedger(tmp_path/"test.sqlite",limits())
    i=l.reserve("nvidia")
    l.finish(i,success=True)
    with pytest.raises(ValueError):
        l.finish(i,success=True)


def test_budget_cannot_change_on_reopen(tmp_path):
    p=tmp_path/"test.sqlite"
    MockLedger(p,limits())
    with pytest.raises(ValueError,match="budget"):
        MockLedger(p,limits(groq_rpm=3))


def test_clock_rollback(tmp_path):
    t=[100]
    l=MockLedger(tmp_path/"test.sqlite",limits(),clock=lambda:t[0])
    charge(l)
    t[0]=99
    with pytest.raises(BudgetStop,match="rollback"):
        charge(l)


def test_separate_provider_caps(tmp_path):
    l=MockLedger(tmp_path/"test.sqlite",limits(groq_total=1))
    charge(l)
    charge(l,"nvidia",0)
    assert sum(r["count"] for r in l.summary()["records"])==2


def test_integrated_ledger(tmp_path):
    import httpx
    from backend.app.ai.phase4_runner import run_mock_experiment
    from backend.tests.test_phase4_runner import limits as session_limits
    from backend.tests.test_phase4_comparison import binding
    ledger=MockLedger(tmp_path/"budget.sqlite",limits(groq_tpm_reservation=100000,
        groq_tpd_reservation=100000))
    b=binding(tmp_path)
    result=run_mock_experiment(session_limits(),lambda q,c:b,
        lambda identity:lambda request:httpx.Response(429),max_runs=1,ledger=ledger)
    assert result["stop_reason"]=="http_429"
    assert ledger.summary()["records"][0]["status"]=="failed"


def test_integration_budget_denial_no_dispatch(tmp_path):
    import pytest
    from backend.app.ai.phase4_runner import run_mock_experiment
    from backend.tests.test_phase4_runner import limits as session_limits
    from backend.tests.test_phase4_comparison import binding
    ledger=MockLedger(tmp_path/"budget.sqlite",limits())
    b=binding(tmp_path)
    result=run_mock_experiment(session_limits(),lambda q,c:b,
        lambda identity:lambda request:pytest.fail("unexpected dispatch"),max_runs=1,ledger=ledger)
    assert result["stop_reason"]=="groq_tpm_reservation_cap"
    assert not ledger.summary()["records"]
