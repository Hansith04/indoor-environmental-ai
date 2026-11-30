"""Synthetic fixtures only; no lecture-hall observations or experimental metrics."""
from datetime import datetime, timedelta, timezone
import sqlite3
import pytest
from backend.app.telemetry.store import EvidenceTools, Observation, Stream, ingest, initialize

T = datetime(2026, 1, 1, tzinfo=timezone.utc)
S = Stream("test-room", "test-device", "fixture-only", "synthetic", "test-run")


def ts(seconds):
    return (T + timedelta(seconds=seconds)).isoformat()


def obs(seconds=60, value=25, quality="valid", stream=S, metric="temperature", unit="degC", ingested=240):
    return Observation(stream, metric, value, unit, ts(seconds), ts(ingested), quality)


@pytest.fixture
def db(tmp_path):
    path = tmp_path / "test.sqlite"
    initialize(path)
    return path


def test_latest_and_provenance(db):
    ingest(db, [obs()])
    result = EvidenceTools(db, S, ts(240)).latest("temperature", ts(120))
    assert result["status"] == "available" and result["value"] == 25
    assert result["stream"]["kind"] == "synthetic" and not result["is_live"]
    assert result["age_seconds"] == 60


def test_missing_pollutant_is_null(db):
    result = EvidenceTools(db, S, ts(240)).latest("co2", ts(120))
    assert result["status"] == "missing" and result["value"] is None


def test_stale_and_bad_latest_not_replaced(db):
    ingest(db, [obs(), obs(120, None, "missing")])
    tools = EvidenceTools(db, S, ts(240))
    assert tools.latest("temperature", ts(90), 20)["status"] == "stale"
    result = tools.latest("temperature", ts(180))
    assert result["status"] == "missing" and result["value"] is None


def test_window_complete(db):
    ingest(db, [obs(60, 20), obs(120, 30)])
    result = EvidenceTools(db, S, ts(240)).window("temperature", ts(0), ts(120), 60)
    assert result["mean"] == 25 and result["coverage"] == 1 and result["valid_count"] == 2


def test_gap_and_off_grid_do_not_produce_mean(db):
    ingest(db, [obs(60), obs(90)])
    result = EvidenceTools(db, S, ts(240)).window("temperature", ts(0), ts(120), 60)
    assert result["status"] == "insufficient" and result["mean"] is None and result["coverage"] == 0.5


def test_stream_isolation_and_live_cutoff(db):
    live = Stream("test-room", "test-device", "fixture-only", "live", "test-run")
    ingest(db, [obs(), obs(60, 30, stream=live, ingested=180)])
    tools = EvidenceTools(db, live, ts(240))
    assert tools.latest("temperature", ts(120))["value"] is None
    assert tools.latest("temperature", ts(180))["value"] == 30


def test_duplicate_batch_rolls_back(db):
    with pytest.raises(sqlite3.IntegrityError):
        ingest(db, [obs(), obs()])
    assert EvidenceTools(db, S, ts(240)).latest("temperature", ts(120))["status"] == "missing"


@pytest.mark.parametrize("kwargs", [{"value": float("nan")}, {"value": True}, {"value": None},
    {"unit": "F"}, {"metric": "humidity", "unit": "%RH", "value": 101}, {"ingested": 0}])
def test_invalid_input(kwargs):
    with pytest.raises(ValueError):
        obs(**kwargs)


def test_timezone_required():
    with pytest.raises(ValueError):
        Observation(S, "temperature", 25, "degC", "2026-01-01T00:00:00", ts(240))


def test_readonly_no_database_created(tmp_path):
    path = tmp_path / "absent.sqlite"
    with pytest.raises(sqlite3.OperationalError):
        EvidenceTools(path, S, ts(240)).latest("temperature", ts(120))
    assert not path.exists()


def test_snapshot_and_bounds(db):
    ingest(db, [obs()])
    tools = EvidenceTools(db, S, ts(120))
    assert tools.latest("temperature", ts(120))["value"] is None
    with pytest.raises(ValueError):
        tools.latest("temperature", ts(180))
    with pytest.raises(ValueError):
        tools.window("temperature", ts(0), ts(120), 7)
