"""Synthetic scoring workflow checks only."""
import pytest
from backend.app.ai.phase4_workflow import workflow
from backend.tests.test_phase4_scoring import label, output, judgment


def test_queue_and_no_partial_report():
    r = workflow([("SYN-1","full","A")], [label()], [output()])
    assert r["pending"] == [["SYN-1","full","A"]] and r["report"] is None


def test_explicit_judgment_aggregates():
    r = workflow([("SYN-1","full","A")], [label()], [output()], [judgment()])
    assert not r["pending"] and r["report"]["groups"]["A"]["supported_coverage"]["rate"] == 1


def test_failure_needs_no_judgment():
    r = workflow([("SYN-1","full","A")], [label()],
                 [output(execution_status="failed", abstained=None)])
    assert not r["pending"] and r["report"]["groups"]["A"]["execution_counts"]["failed"] == 1


def test_duplicate_output_rejected():
    with pytest.raises(ValueError):
        workflow([("SYN-1","full","A")], [label()], [output(), output()])


def test_structured_abstention():
    l = label(answerable=False, intent="latest") | {"expected_status":"missing"}
    o = output("C", abstained=True, answer=None, model_text=None,
               evidence={"latest":{"status":"missing","value":None}},
               reasons=["missing"], cited_evidence_ids=[], available_evidence_ids=[])
    r = workflow([("SYN-1","full","C")], [l], [o])
    assert r["automatic_judgments"] == 1
    assert r["report"]["groups"]["C"]["appropriate_abstention"]["rate"] == 1


def test_unexpected_abstention_reason_queued():
    l = label(answerable=False, intent="latest") | {"expected_status":"missing"}
    o = output("C", abstained=True, answer=None, model_text=None,
               evidence={"latest":{"status":"stale","value":None}},
               reasons=["stale"], cited_evidence_ids=[], available_evidence_ids=[])
    assert workflow([("SYN-1","full","C")], [l], [o])["report"] is None


def test_numeric_actual_canonical_response():
    from backend.app.ai.phase3b import permitted_answer
    l = label() | {"metric":"temperature", "reference_start":"a", "reference_end":"b",
                   "numerical":{"mean":"20","min":"19","max":"21","count":12,"unit":"degC"}}
    e = dict(status="available", metric="temperature", unit="degC", start="a", end="b",
             mean=20, min=19, max=21, valid_count=12, stream={"kind":"replay"})
    o = output("C", request={"intent":"window"}, evidence={"window":e})
    o["answer"] = o["model_text"] = permitted_answer(o)
    assert workflow([("SYN-1","full","C")], [l], [o])["automatic_judgments"] == 1
    o["model_text"] += " invented"
    assert workflow([("SYN-1","full","C")], [l], [o])["report"] is None
