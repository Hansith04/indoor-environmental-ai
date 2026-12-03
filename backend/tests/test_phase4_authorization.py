"""Synthetic amended authorization gate; no local artifacts, secrets or network."""
from datetime import date
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from run_phase4_hosted import validate_approval, validate_execution_authorization


def authorization(**kw):
    return dict(candidate_sha256="a"*64, researcher_authorized=True, rubric_accepted=True,
        synthetic_tests_passed=True, operator="synthetic researcher",
        authorization_date=date.today().isoformat(), authorization_evidence="synthetic pilot",
        review_method="researcher_authorized_audit", independent_review_claimed=False,
        nvidia_daily_allowance_unknown_accepted=True, groq_free_only=True,
        nvidia_free_only=True, no_paid_fallback=True, quota_verified_date=date.today().isoformat(),
        quota_evidence="synthetic", limits=dict(groq_rpm=20,nvidia_rpm=10,groq_rpd=240,
        nvidia_rpd=144,groq_tpm_reservation=8000,groq_tpd_reservation=180000,
        groq_total=240,nvidia_total=144)) | kw


def audit(**kw):
    return dict(result="PASS", labels_machine_checked=60, worksheet_modified=False,
        recorded_student_decisions=dict(approved=12,pending=48,needs_correction=0)) | kw


def check(a=None, evidence=None):
    return validate_approval(authorization() if a is None else a,
        {"candidate_sha256":"a"*64}, audit() if evidence is None else evidence)


def test_audited_pilot_does_not_require_external_approval():
    assert check().groq_total == 240


@pytest.mark.parametrize("change", [
    {"researcher_authorized":False}, {"rubric_accepted":False},
    {"synthetic_tests_passed":False}, {"independent_review_claimed":True},
    {"nvidia_daily_allowance_unknown_accepted":False}, {"no_paid_fallback":False},
    {"review_method":"approved_spot_check"}, {"candidate_sha256":"b"*64},
    {"quota_verified_date":"2000-01-01"}, {"authorization_evidence":""},
])
def test_reject_invalid_authorization(change):
    with pytest.raises(ValueError):
        check(authorization(**change))


@pytest.mark.parametrize("change", [
    {"result":"FAIL"}, {"labels_machine_checked":59}, {"worksheet_modified":True},
    {"recorded_student_decisions":dict(approved=12,pending=47,needs_correction=1)},
])
def test_reject_invalid_audit(change):
    with pytest.raises(ValueError):
        check(evidence=audit(**change))


def test_resume_rejects_paid_fallback():
    with pytest.raises(ValueError):
        validate_execution_authorization(authorization(no_paid_fallback=False))
