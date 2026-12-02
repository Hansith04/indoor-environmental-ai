"""Synthetic reference arithmetic and scope tests; no actual source access."""
from datetime import datetime,timedelta,timezone
from decimal import Decimal
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"scripts"))
# Repository root is parents[2] for backend/tests/test_*.py.
from prepare_phase4_references import reference,valid
from backend.app.ai.phase4_comparison import registry
import pytest

A=datetime(2024,7,1,tzinfo=timezone.utc)
def q(id):
    return next(x for x in registry() if x.id==id)
def rows(n=12):
    return {A+timedelta(minutes=5*i):{"temperature":Decimal(i),"humidity":Decimal(50),
            "co2":Decimal(500),"pm25":Decimal(4),"pm10":Decimal(5)} for i in range(1,n+1)}

@pytest.mark.parametrize("condition",["full","reduced"])
def test_mean(condition):
    r=reference(q("OL-N1"),condition,A,A+timedelta(hours=1),rows())
    assert r["answerable"] and r["numerical"]["mean"]=="6.5"
    assert r["numerical"]["count"]==12

def test_mask():
    r=reference(q("OL-N2"),"reduced",A,A+timedelta(hours=1),rows())
    assert not r["answerable"] and r["numerical"] is None and r["valid_slots"]==0

def test_stale():
    r=reference(q("OL-M2"),"full",A,A+timedelta(hours=1),rows(10))
    assert r["expected_status"]=="stale" and r["age_seconds"]==600 and r["numerical"] is None

def test_gap():
    r=reference(q("OL-C1"),"full",A,A+timedelta(hours=24),rows())
    assert not r["answerable"] and r["valid_slots"]==12 and r["expected_slots"]==288

@pytest.mark.parametrize("id,value",[("OL-G1",50),("OL-G2",200),("TU-G1",100),("TU-G2",15),("VN-G1",45)])
def test_guidelines(id,value):
    r=reference(q(id),"full",A,A+timedelta(hours=1),{})
    assert r["answerable"] and r["guideline_value"]==value

def test_mismatch():
    r=reference(q("OL-X1"),"full",A,A+timedelta(hours=1),{})
    assert not r["answerable"] and r["reason"]=="no_matching_record_in_frozen_corpus"

def test_quality():
    v=next(iter(rows().values()))
    v["co2"]=Decimal(5000)
    v["pm25"]=Decimal(6)
    assert not valid(v,"co2") and not valid(v,"pm25") and not valid(v,"pm10")
