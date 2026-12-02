"""Phase 4A trusted per-case replay binding. No source selection or hosted calls."""
import hashlib
import json
import re
import sqlite3
from contextlib import closing
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path

from backend.app.ai.phase3a import DOI, ROOMS, SOURCE_HASHES, Request
from backend.app.telemetry.store import EvidenceTools, Stream, UNITS, utc

RUN = "urbino-v1-evaluation-01"
FULL = frozenset(("temperature", "humidity", "co2", "pm25", "pm10"))
REDUCED = frozenset(("temperature", "humidity"))
STRATA = {
    "assessment24": (1, 3, 288),
    "assessment8": (3, 5, 96),
    "stale_latest": (5, 7, 12),
    "numeric_shared": (7, 9, 12),
    "numeric_pollutant": (9, 11, 12),
    "masked_latest": (11, 13, 12),
}
MANIFEST_KEYS = frozenset((
    "version", "case_id", "condition", "room", "stratum", "run", "doi",
    "source_sha256", "database_sha256", "start_exclusive", "end_inclusive",
    "snapshot_at", "cadence_seconds", "source_slots",
))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def unique_object(pairs):
    obj = {}
    for k, v in pairs:
        require(k not in obj, "Duplicate manifest key")
        obj[k] = v
    return obj


def case_identity(case_id):
    require(type(case_id) is str, "Invalid case ID")
    matches = [(r, s) for r in ROOMS for s in STRATA if case_id == f"{r}--{s}"]
    require(len(matches) == 1, "Unknown case ID")
    return matches[0]


def boundary(month):
    return datetime(2025, 1, 1, tzinfo=timezone.utc) if month == 13 else datetime(2024, month, 1, tzinfo=timezone.utc)


def checked_file(root, *parts):
    # Reject symlinks below the trusted root and never resolve an agent-supplied path.
    path = Path(root).resolve()
    for part in parts:
        path = path / part
        require(not path.is_symlink(), "Symlink rejected")
    require(path.is_file(), "Missing evaluation artifact")
    return path


def validate_manifest(m, condition, case_id):
    room, stratum = case_identity(case_id)
    require(type(m) is dict and set(m) == MANIFEST_KEYS, "Unexpected manifest fields")
    require(type(m["version"]) is int and m["version"] == 1 and m["condition"] == condition
            and m["case_id"] == case_id and m["room"] == room and m["stratum"] == stratum
            and m["run"] == RUN and m["doi"] == DOI and m["source_sha256"] == SOURCE_HASHES[room]
            and type(m["cadence_seconds"]) is int and m["cadence_seconds"] == 300,
            "Unexpected manifest identity")
    require(type(m["database_sha256"]) is str and re.fullmatch(r"[0-9a-f]{64}", m["database_sha256"]),
            "Invalid database digest")
    start, end, snapshot = (utc(m[k]) for k in ("start_exclusive", "end_inclusive", "snapshot_at"))
    a, b = datetime.fromisoformat(start), datetime.fromisoformat(end)
    first, last, slots = STRATA[stratum]
    lo = max(boundary(first), datetime(2024, 1, 2, tzinfo=timezone.utc))
    hi = boundary(last)
    require(lo <= a < b <= hi and b - a == timedelta(minutes=5 * slots)
            and (a - lo) % timedelta(minutes=5 * slots) == timedelta(0) and end <= snapshot,
            "Invalid evaluation interval")
    n = m["source_slots"]
    require(type(n) is int and 0 < n <= slots, "Invalid source slot count")
    if stratum.startswith("numeric") or stratum == "masked_latest":
        require(n == slots, "Complete case must have all source slots")
    else:
        require(n < slots, "Gap case must contain source gaps")
    return start, end, snapshot


def inspect_database(path, stream, condition, start, end, snapshot, source_slots, stratum):
    """Inspect only the selected database. Never read its paired condition or source CSV."""
    allowed = FULL if condition == "full" else REDUCED
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as conn:
        conn.execute("PRAGMA query_only=ON")
        rows = conn.execute("""SELECT room,device,source,kind,run,metric,unit,observed_at,
                              ingested_at,quality,value FROM observations""").fetchall()
    require(len(rows) == source_slots * len(allowed), "Unexpected database row count")
    times = {m: {} for m in allowed}
    a, b = datetime.fromisoformat(start), datetime.fromisoformat(end)
    for row in rows:
        identity, metric, unit, observed, ingested, quality, value = row[:5], *row[5:]
        require(identity == stream.params() and metric in allowed and unit == UNITS[metric],
                "Unexpected stream, metric or unit")
        t = datetime.fromisoformat(utc(observed))
        require(observed == utc(observed) and ingested == utc(ingested)
                and a < t <= b and (t - a) % timedelta(minutes=5) == timedelta(0)
                and observed <= ingested <= snapshot, "Unexpected observation time")
        require(quality in ("valid", "suspect", "invalid", "missing")
                and (value is None) == (quality == "missing"), "Unexpected quality/value")
        # Reuse existing Observation validation, including finite numeric and physical bounds.
        from backend.app.telemetry.store import Observation
        Observation(stream, metric, value, unit, observed, ingested, quality)
        require(observed not in times[metric], "Duplicate observation")
        times[metric][observed] = quality
    reference = set(times["temperature"])
    require(len(reference) == source_slots and all(set(t) == reference for t in times.values()),
            "Metric timestamp mismatch")
    if stratum.startswith("numeric") or stratum == "masked_latest":
        require(all(q == "valid" for t in times.values() for q in t.values()),
                "Incomplete screened case")
    if stratum == "stale_latest":
        latest = max(reference)
        require(b - datetime.fromisoformat(latest) >= timedelta(minutes=10)
                and all(t[latest] == "valid" for t in times.values()), "Invalid stale case")
    if condition == "full" and stratum in ("assessment24", "assessment8"):
        metric = "pm25" if stratum == "assessment24" else "pm10"
        require("valid" in times[metric].values(), "No eligible assessment reading")


class CaseTools:
    """Case-scoped read-only interface; no arbitrary time or metric arguments from the LLM."""
    def __init__(self, tools, start, end, condition):
        self._tools = tools
        self.stream, self.snapshot_at = tools.stream, tools.snapshot_at
        self.start, self.end, self.condition = start, end, condition

    def latest(self, metric, as_of, max_age_seconds=300):
        require(metric in FULL and utc(as_of) == self.end and max_age_seconds == 300,
                "Unbound latest request")
        return self._tools.latest(metric, self.end, 300)

    def window(self, metric, start, end, cadence_seconds):
        a, b = utc(start), utc(end)
        require(metric in FULL and self.start <= a < b == self.end and cadence_seconds == 300
                and datetime.fromisoformat(b) - datetime.fromisoformat(a) in
                (timedelta(hours=1), timedelta(hours=8), timedelta(hours=24)),
                "Unbound window request")
        return self._tools.window(metric, a, b, 300)


@dataclass(frozen=True)
class EvaluationBinding:
    tools: CaseTools
    condition: str
    case_id: str
    start: str
    end: str
    database_sha256: str
    source_sha256: str
    manifest_sha256: str

    def provenance(self):
        return {"condition": self.condition, "case_id": self.case_id,
                "stream": asdict(self.tools.stream), "snapshot_at": self.tools.snapshot_at,
                "slice_start_exclusive": self.start, "slice_end_inclusive": self.end,
                "database_sha256": self.database_sha256, "source_sha256": self.source_sha256,
                "manifest_sha256": self.manifest_sha256, "cadence_seconds": 300,
                "purpose": "evaluation preparation; historical replay, not live"}


def bind_evaluation(root, condition, case_id, expected_manifest_sha256):
    """Root and expected digest must come from trusted frozen runner, not from the manifest/LLM."""
    require(condition in ("full", "reduced"), "Unknown condition")
    room, stratum = case_identity(case_id)
    require(type(expected_manifest_sha256) is str and re.fullmatch(r"[0-9a-f]{64}", expected_manifest_sha256),
            "Trusted manifest pin required")
    manifest = checked_file(root, condition, case_id, "manifest.json")
    raw = manifest.read_bytes()
    require(digest(raw) == expected_manifest_sha256, "Manifest digest mismatch")
    m = json.loads(raw, object_pairs_hook=unique_object)
    start, end, snapshot = validate_manifest(m, condition, case_id)
    db = checked_file(root, condition, case_id, "observations.sqlite")
    require(digest(db.read_bytes()) == m["database_sha256"], "Database digest mismatch")
    # SQLite WAL/journal files could alter a pinned main-file view.
    require(not any(Path(str(db) + suffix).exists() or Path(str(db) + suffix).is_symlink()
                    for suffix in ("-wal", "-shm", "-journal")), "SQLite sidecar rejected")
    stream = Stream(room, "published-classroom-stream", DOI, "replay", RUN + ":" + case_id)
    inspect_database(db, stream, condition, start, end, snapshot, m["source_slots"], stratum)
    require(digest(db.read_bytes()) == m["database_sha256"], "Database changed during validation")
    tools = CaseTools(EvidenceTools(db, stream, snapshot), start, end, condition)
    return EvaluationBinding(tools, condition, case_id, start, end, m["database_sha256"],
                             m["source_sha256"], expected_manifest_sha256)


def validate_case_request(binding, request):
    """Reject measurement requests mismatched to trusted stratum before graph/provider use."""
    require(isinstance(request, Request), "Trusted structured request required")
    room, stratum = case_identity(binding.case_id)
    shared = {"olivetti": "temperature", "turing": "humidity", "von_neumann": "temperature"}
    pollutants = {"olivetti": "co2", "turing": "pm25", "von_neumann": "pm10"}
    if request.intent == "guideline":
        require(stratum == "numeric_shared", "Guideline controls must use shared numeric binding")
        return
    expected = {
        "assessment24": ("assessment", "pm25", 24),
        "assessment8": ("assessment", "pm10", 8),
        "stale_latest": ("latest", shared[room], 1),
        "numeric_shared": ("window", shared[room], 1),
        "numeric_pollutant": ("window", pollutants[room], 1),
        "masked_latest": ("latest", pollutants[room], 1),
    }[stratum]
    require((request.intent, request.metric, request.hours) == expected and request.authority == "sl",
            "Request does not match evaluation case")
