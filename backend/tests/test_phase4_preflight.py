"""Offline candidate validation with synthetic audit metadata."""
import sys
from pathlib import Path
import pytest

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"scripts"))
from preflight_phase4 import make_candidate


def audit(**kw):
    return dict(result="PASS",labels_machine_checked=60,worksheet_modified=False,
        recorded_student_decisions={"approved":12,"pending":48,"needs_correction":0},
        reference_sha256="a"*64,corpus_sha256="b"*64,worksheet_sha256="c"*64)|kw


def candidate(a=None,pins=None):
    return make_candidate(audit() if a is None else a,
        {"file":"d"*64} if pins is None else pins,{"GROQ_API_KEY":True},"mock")


def test_readiness_never_authorizes():
    r=candidate()
    assert r["planned_runs"]==180 and r["hosted_requests"]==0
    assert not r["heldout_execution_authorized"] and not r["protocol_frozen"]


def test_pin_deterministic_and_sensitive():
    assert candidate()["candidate_sha256"]==candidate()["candidate_sha256"]
    assert candidate()["candidate_sha256"]!=candidate(pins={"file":"e"*64})["candidate_sha256"]


@pytest.mark.parametrize("a",[audit(result="FAIL"),audit(labels_machine_checked=59),
    audit(worksheet_modified=True),audit(recorded_student_decisions={
    "approved":12,"pending":47,"needs_correction":1})])
def test_invalid_audit(a):
    with pytest.raises(ValueError):
        candidate(a)


def test_no_implementation_pins():
    with pytest.raises(ValueError):
        candidate(pins={})
