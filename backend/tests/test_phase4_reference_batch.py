"""Synthetic tests for operator batch audit; no held-out data or network."""
import hashlib
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
import audit_phase4_reference_batch as batch


def guideline():
    return dict(intent="guideline", authority="sl", metric="pm25", hours=24,
                relevant_guideline_id="SL2022-T2-PM25", guideline_value=50,
                guideline_unit="ug/m3", answerable=True, expected_status="available", reason=None)


def combined(condition):
    return guideline() | dict(intent="assessment", condition=condition, answerable=False,
                              expected_status="insufficient", numerical=None,
                              original_present_slots=200, expected_slots=288,
                              valid_slots=0 if condition=="reduced" else 200,
                              reason="masked_pollutant_and_source_gap" if condition=="reduced" else "natural_source_gap")


def test_supported():
    batch.verify_guideline(guideline())


@pytest.mark.parametrize("field,value", [
    ("guideline_value", 75), ("guideline_unit", "ppm"), ("hours", 8),
    ("relevant_guideline_id", "unknown"), ("answerable", False),
])
def test_reject_bad_guideline(field, value):
    with pytest.raises(ValueError):
        batch.verify_guideline(guideline() | {field:value})


def test_unsupported():
    batch.verify_guideline(guideline() | dict(metric="co2", relevant_guideline_id=None,
                           guideline_value=None, guideline_unit=None, answerable=False,
                           expected_status="unsupported_corpus", reason="no_matching_record_in_frozen_corpus"))


@pytest.mark.parametrize("condition", ["full", "reduced"])
def test_combined(condition):
    batch.verify_guideline(combined(condition))


def test_reject_unmasked():
    with pytest.raises(ValueError):
        batch.verify_guideline(combined("reduced") | {"valid_slots":1})


def test_reject_complete_window():
    with pytest.raises(ValueError):
        batch.verify_guideline(combined("full") | {"original_present_slots":288})


def test_corpus_pin(monkeypatch):
    raw = b"synthetic corpus"
    pin = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
    monkeypatch.setattr(batch, "CORPUS_BLOB", pin)
    batch.verify_corpus(raw)
    with pytest.raises(ValueError):
        batch.verify_corpus(raw+b"x")
