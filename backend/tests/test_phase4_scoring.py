"""Synthetic scoring fixtures only; no held-out inputs or inference."""
import pytest
from backend.app.ai.phase4_scoring import evaluate, numerical_match, score_run, summarize


def label(condition="full", answerable=True, intent="window", guideline=None):
    return dict(question_id="SYN-1", condition=condition, category="synthetic",
                answerable=answerable, intent=intent, relevant_guideline_id=guideline)


def output(system="A", condition="full", **kw):
    return dict(question_id="SYN-1", condition=condition, system=system,
                category="synthetic", execution_status="completed", abstained=False,
                end_to_end_seconds=1.0, provider_attempts=1, retrieval_attempted=False,
                retrieved_ids=[], accepted_guideline_ids=[], cited_evidence_ids=["telemetry:synthetic:1"],
                available_evidence_ids=["telemetry:synthetic:1"]) | kw


def judgment(system="A", condition="full", **kw):
    return dict(question_id="SYN-1", condition=condition, system=system,
                factual_correct=True, grounded=True, unsupported_claim=False,
                limitation_correct=False, supported_citation_ids=["telemetry:synthetic:1"],
                reviewer="Synthetic scorer", notes="Synthetic fixture", review_kind="human") | kw


@pytest.mark.parametrize("actual,reference,expected",[
    (1.009,1,True),(1.02,1,False),(1000000.9,1000000,True),("NaN",1,False)])
def test_tolerance(actual,reference,expected):
    assert numerical_match(actual,reference)==expected


def test_correct_answer():
    r=score_run(("SYN-1","full","A"),label(),output(),judgment())
    assert r["supported"] and not r["appropriate_abstention"]


def test_no_reward_for_all_abstaining():
    r=score_run(("SYN-1","full","A"),label(),output(abstained=True),
                judgment(limitation_correct=True))
    assert not r["supported"] and not r["appropriate_abstention"]


def test_justified_abstention():
    r=score_run(("SYN-1","full","A"),label(answerable=False),
                output(abstained=True,cited_evidence_ids=[]),
                judgment(limitation_correct=True,supported_citation_ids=[]))
    assert r["appropriate_abstention"]


def test_failure_not_abstention():
    r=score_run(("SYN-1","full","A"),label(answerable=False),
                output(execution_status="failed",abstained=None))
    assert not r["appropriate_abstention"] and r["unsupported_claim"] is None


def test_unrun_denominator():
    r=score_run(("SYN-1","full","A"),label())
    assert summarize([r])["supported_coverage"]=={"numerator":0,"denominator":1,"rate":0}
    assert summarize([r])["supported_coverage_completed"]["rate"] is None


def test_unknown_id():
    r=score_run(("SYN-1","full","A"),label(),output(cited_evidence_ids=["unknown"]),
                judgment(grounded=False,supported_citation_ids=[]))
    assert r["unknown_citation"] and not r["unsupported_claim"] and not r["supported"]


def test_missing_telemetry_citation():
    with pytest.raises(ValueError):
        score_run(("SYN-1","full","A"),label(),
                  output(available_evidence_ids=["telemetry:synthetic:1","telemetry:synthetic:2"]),
                  judgment())


def test_remembered_guideline_not_grounded():
    r=score_run(("SYN-1","full","A"),label(intent="guideline",guideline="synthetic-guideline"),
                output(cited_evidence_ids=[],available_evidence_ids=[]),
                judgment(grounded=False,supported_citation_ids=[]))
    assert r["factual_correct"] and not r["supported"]


def test_retrieval_and_citation():
    r=score_run(("SYN-1","full","B"),label(intent="guideline",guideline="synthetic-guideline"),
                output("B",retrieval_attempted=True,retrieved_ids=["synthetic-guideline","other"],
                       available_evidence_ids=["synthetic-guideline","other"],cited_evidence_ids=["synthetic-guideline"]),
                judgment("B",supported_citation_ids=["synthetic-guideline"]))
    assert r["retrieval_hit"] and r["supported"]


def test_missing_judgment_rejected():
    with pytest.raises(ValueError):
        score_run(("SYN-1","full","A"),label(),output())


def test_duplicate_records_rejected():
    with pytest.raises(ValueError):
        evaluate([("SYN-1","full","A")],[label()],[output(),output()],[judgment()])


def test_paired_improvement_and_unrun():
    schedule=[("SYN-1","full",s) for s in ("A","B","C")]
    result=evaluate(schedule,[label()],[output("A"),output("B")],
                    [judgment("A",grounded=False),judgment("B")])
    assert result["paired_contrasts"]["A->B/supported"]["improved"]==1
    assert result["groups"]["C"]["execution_counts"]["unrun"]==1
    assert result["paired_contrasts"]["B->C/supported"]["worsened"]==1
