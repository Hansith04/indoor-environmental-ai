"""Synthetic evaluation binding fixtures only. Never read the Urbino CSV or hosted providers."""
import hashlib
import json
from datetime import datetime, timedelta

import pytest

from backend.app.ai.phase3a import DOI, SOURCE_HASHES, Request, telemetry
from backend.app.ai.phase4_binding import (
    FULL, REDUCED, RUN, bind_evaluation, validate_case_request,
)
from backend.app.telemetry.store import Observation, Stream, UNITS, ingest, initialize, utc


def fixture(root, condition="full", stratum="numeric_shared", *, leak=False):
    room = "olivetti"
    case = room + "--" + stratum
    start = utc({"numeric_shared": "2024-07-01T00:00:00Z",
                 "masked_latest": "2024-11-01T00:00:00Z",
                 "stale_latest": "2024-05-01T00:00:00Z",
                 "assessment24": "2024-01-02T00:00:00Z"}[stratum])
    a = datetime.fromisoformat(start)
    width = 288 if stratum == "assessment24" else 12
    end = utc((a + timedelta(minutes=5*width)).isoformat())
    slots = list(range(1, width+1))
    if stratum == "stale_latest":
        slots = slots[:-2]
    if stratum == "assessment24":
        slots = slots[:-1]
    snapshot = utc("2026-12-02T00:00:00Z")
    folder = root / condition / case
    folder.mkdir(parents=True)
    db = folder / "observations.sqlite"
    initialize(db)
    stream = Stream(room, "published-classroom-stream", DOI, "replay", RUN + ":" + case)
    metrics = FULL if condition == "full" or leak else REDUCED
    ingest(db, [Observation(stream, m, 20.0, UNITS[m],
                            (a + timedelta(minutes=5*i)).isoformat(), snapshot)
                for i in slots for m in sorted(metrics)])
    manifest = dict(version=1, case_id=case, condition=condition, room=room,
                    stratum=stratum, run=RUN, doi=DOI, source_sha256=SOURCE_HASHES[room],
                    database_sha256=hashlib.sha256(db.read_bytes()).hexdigest(),
                    start_exclusive=start, end_inclusive=end, snapshot_at=snapshot,
                    cadence_seconds=300, source_slots=len(slots))
    p = folder / "manifest.json"
    p.write_text(json.dumps(manifest))
    return case, p, db, manifest


def pin(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def test_matched_conditions(tmp_path):
    case, fp, _, _ = fixture(tmp_path)
    _, rp, _, _ = fixture(tmp_path, "reduced")
    full = bind_evaluation(tmp_path, "full", case, pin(fp))
    reduced = bind_evaluation(tmp_path, "reduced", case, pin(rp))
    req = Request("window", "temperature")
    validate_case_request(full, req)
    validate_case_request(reduced, req)
    assert telemetry(full, req, "window")["mean"] == telemetry(reduced, req, "window")["mean"] == 20.0
    assert full.provenance()["purpose"].startswith("evaluation preparation")
    assert full.database_sha256 != reduced.database_sha256


def test_reduced_only(tmp_path):
    case, p, _, _ = fixture(tmp_path, "reduced", "masked_latest")
    b = bind_evaluation(tmp_path, "reduced", case, pin(p))
    req = Request("latest", "co2")
    validate_case_request(b, req)
    result = telemetry(b, req, "latest")
    assert result["status"] == "missing" and result["value"] is None
    assert not (tmp_path / "full").exists()


def test_full_latest(tmp_path):
    case, p, _, _ = fixture(tmp_path, "full", "masked_latest")
    b = bind_evaluation(tmp_path, "full", case, pin(p))
    assert telemetry(b, Request("latest", "co2"), "latest")["value"] == 20.0


def test_stale(tmp_path):
    case, p, _, _ = fixture(tmp_path, "reduced", "stale_latest")
    b = bind_evaluation(tmp_path, "reduced", case, pin(p))
    req = Request("latest", "temperature")
    validate_case_request(b, req)
    r = telemetry(b, req, "latest")
    assert r["status"] == "stale" and r["age_seconds"] == 600 and r["value"] is None


def test_natural_gap(tmp_path):
    case, p, _, _ = fixture(tmp_path, "full", "assessment24")
    b = bind_evaluation(tmp_path, "full", case, pin(p))
    req = Request("assessment", "pm25", 24)
    validate_case_request(b, req)
    r = telemetry(b, req, "window")
    assert r["status"] == "insufficient" and r["mean"] is None
    assert r["valid_count"] == 287 and r["expected_count"] == 288


@pytest.mark.parametrize("condition,case_id", [("other", "olivetti--numeric_shared"),
                                                ("full", "../outside")])
def test_invalid_identity(tmp_path, condition, case_id):
    with pytest.raises(ValueError):
        bind_evaluation(tmp_path, condition, case_id, "0"*64)


def test_manifest_pin(tmp_path):
    case, p, _, _ = fixture(tmp_path)
    with pytest.raises(ValueError, match="Manifest digest"):
        bind_evaluation(tmp_path, "full", case, "0"*64)


def test_db_pin(tmp_path):
    case, p, db, _ = fixture(tmp_path)
    with db.open("ab") as f:
        f.write(b"tamper")
    with pytest.raises(ValueError, match="Database digest"):
        bind_evaluation(tmp_path, "full", case, pin(p))


def test_mask_leak(tmp_path):
    case, p, _, _ = fixture(tmp_path, "reduced", leak=True)
    with pytest.raises(ValueError, match="row count"):
        bind_evaluation(tmp_path, "reduced", case, pin(p))


@pytest.mark.parametrize("field,value", [("condition", "reduced"), ("source_sha256", "0"*64),
                                         ("start_exclusive", "2024-01-01T00:00:00Z"),
                                         ("gold_answer", "not permitted")])
def test_manifest_contract(tmp_path, field, value):
    case, p, _, m = fixture(tmp_path)
    m[field] = value
    p.write_text(json.dumps(m))
    with pytest.raises(ValueError):
        bind_evaluation(tmp_path, "full", case, pin(p))


def test_bound_requests(tmp_path):
    case, p, _, _ = fixture(tmp_path)
    b = bind_evaluation(tmp_path, "full", case, pin(p))
    with pytest.raises(ValueError):
        validate_case_request(b, Request("window", "co2"))
    with pytest.raises(ValueError):
        b.tools.window("temperature", "2024-06-30T23:00:00Z", b.end, 300)
    with pytest.raises(ValueError):
        b.tools.latest("temperature", b.start, 300)
    with pytest.raises(ValueError):
        b.tools.latest("temperature", b.end, 600)
    validate_case_request(b, Request("guideline", "pm25", 24))


def test_sidecar(tmp_path):
    case, p, db, _ = fixture(tmp_path)
    db.with_name(db.name + "-wal").write_bytes(b"")
    with pytest.raises(ValueError, match="sidecar"):
        bind_evaluation(tmp_path, "full", case, pin(p))


def test_symlink(tmp_path):
    case, p, db, _ = fixture(tmp_path)
    moved = db.with_name("other.sqlite")
    db.rename(moved)
    db.symlink_to(moved)
    with pytest.raises(ValueError, match="Symlink"):
        bind_evaluation(tmp_path, "full", case, pin(p))
