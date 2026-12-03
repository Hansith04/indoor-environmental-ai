"""Synthetic acceptance checks for symmetric primary scoring; no hosted requests."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"scripts"))
from score_phase4_hosted import load_journal
from backend.app.ai.phase4_workflow import workflow
from backend.app.ai.phase4_ledger import MockLedger
from backend.tests.test_phase4_hosted import limits
from backend.tests.test_phase4_scoring import label, output, judgment


def test_c_abstention_requires_explicit_primary_judgment():
    l=label(answerable=False,intent="latest")|{"expected_status":"missing"}
    o=output("C",abstained=True,answer=None,model_text=None,
        evidence={"latest":{"status":"missing","value":None}},
        reasons=["missing"],cited_evidence_ids=[],available_evidence_ids=[])
    r=workflow([("SYN-1","full","C")],[l],[o],allow_structured=False)
    assert r["pending"]==[["SYN-1","full","C"]]
    assert r["automatic_judgments"]==0 and r["report"] is None


def test_explicit_primary_judgment_accepted():
    r=workflow([("SYN-1","full","A")],[label()],[output()],
        [judgment()],allow_structured=False)
    assert r["automatic_judgments"]==0 and r["report"] is not None


def test_automated_primary_judgment_rejected():
    with pytest.raises(ValueError):
        workflow([("SYN-1","full","A")],[label()],[output()],
            [judgment()|{"review_kind":"automated_structured"}],allow_structured=False)


def test_mock_ledger_rejected(tmp_path):
    p=tmp_path/"mock.sqlite"
    MockLedger(p,limits())
    with pytest.raises(ValueError):
        load_journal(p,"a"*64)
