"""Synthetic review audit tests; no actual snapshots, labels or APIs."""
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"scripts"))
from review_phase4_references import close_number, compare_evidence, review_status, FIELDS
import pytest


def record():
    return dict.fromkeys(FIELDS,"") | {"question_id":"test","condition":"full","decision":"pending"}


def test_roundoff():
    assert close_number(6.500000000000001,"6.5")
    assert not close_number(6.51,"6.5")


def test_window():
    label=dict(intent="window",metric="temperature",expected_status="available",expected_slots=12,
               valid_slots=12,numerical=dict(mean="6.5",min="1",max="12",count=12,unit="degC"))
    e=dict(status="available",metric="temperature",expected_count=12,valid_count=12,
           mean=6.5,min=1,max=12,unit="degC")
    compare_evidence(label,e)
    with pytest.raises(ValueError):
        compare_evidence(label,e|{"mean":7})


def test_mask_no_value():
    label=dict(intent="window",metric="co2",expected_status="insufficient",
               expected_slots=12,valid_slots=0,numerical=None)
    e=dict(metric="co2",status="insufficient",expected_count=12,valid_count=0,mean=None)
    compare_evidence(label,e)
    with pytest.raises(ValueError):
        compare_evidence(label,e|{"mean":1})


def test_latest():
    label=dict(intent="latest",metric="temperature",expected_status="available",age_seconds=0,
               numerical=dict(value="20",unit="degC",observed_at="2024-01-02T00:00:00+00:00"))
    e=dict(metric="temperature",status="available",age_seconds=0,value=20,unit="degC",
           observation={"observed_at":"2024-01-02T00:00:00.000000+00:00"})
    compare_evidence(label,e)


def test_pending():
    r=record()
    assert review_status([r],[r])=={"pending":1}


def test_review_requires_identity_notes():
    r=record()
    with pytest.raises(ValueError):
        review_status([r],[r|{"decision":"approved"}])


def test_review_valid_entry():
    r=record()
    assert review_status([r],[r|{"decision":"approved","reviewer":"Synthetic reviewer",
                                 "review_date":"2024-01-01","review_notes":"Synthetic check"}])=={"approved":1}


def test_reference_mutation_rejected():
    r=record()
    with pytest.raises(ValueError):
        review_status([r],[r|{"reference_details":"changed"}])


def test_rejected_label_not_approved():
    r=record()
    assert review_status([r],[r|{"decision":"needs_correction","reviewer":"Synthetic reviewer",
                                 "review_date":"2024-01-01","review_notes":"Synthetic correction"}])=={"needs_correction":1}
