"""Validated SQLite telemetry and bounded, read-only evidence tools."""
from contextlib import closing
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta, timezone
from math import fsum, isfinite
from pathlib import Path
import sqlite3

UNITS = {"temperature": "degC", "humidity": "%RH", "illuminance": "lux",
         "co2": "ppm", "pm25": "ug/m3", "pm10": "ug/m3"}
KINDS = {"live", "replay", "synthetic", "estimated", "external"}
QUALITIES = {"valid", "suspect", "invalid", "missing"}


def utc(value: str) -> str:
    parsed = datetime.fromisoformat(value)
    if parsed.utcoffset() is None:
        raise ValueError("Timezone required")
    return parsed.astimezone(timezone.utc).isoformat(timespec="microseconds")


@dataclass(frozen=True)
class Stream:
    room: str
    device: str
    source: str
    kind: str
    run: str

    def __post_init__(self):
        if any(not isinstance(x, str) or not x.strip() for x in asdict(self).values()):
            raise ValueError("Nonempty stream identity required")
        if self.kind not in KINDS:
            raise ValueError("Unknown provenance kind")

    def params(self):
        return self.room, self.device, self.source, self.kind, self.run


@dataclass(frozen=True)
class Observation:
    stream: Stream
    metric: str
    value: float | None
    unit: str
    observed_at: str
    ingested_at: str
    quality: str = "valid"

    def __post_init__(self):
        if self.metric not in UNITS or self.unit != UNITS[self.metric]:
            raise ValueError("Unknown metric or noncanonical unit")
        if self.quality not in QUALITIES or (self.value is None) != (self.quality == "missing"):
            raise ValueError("Missing values must be null and marked missing")
        if self.value is not None:
            if isinstance(self.value, bool) or not isinstance(self.value, (int, float)) or not isfinite(self.value):
                raise ValueError("Finite numeric value required")
            if self.metric == "humidity" and not 0 <= self.value <= 100:
                raise ValueError("Humidity outside physical bounds")
            if self.metric != "temperature" and self.value < 0:
                raise ValueError("Negative non-temperature value")
            if self.metric == "temperature" and self.value < -273.15:
                raise ValueError("Temperature below absolute zero")
        object.__setattr__(self, "observed_at", utc(self.observed_at))
        object.__setattr__(self, "ingested_at", utc(self.ingested_at))
        if self.observed_at > self.ingested_at:
            raise ValueError("Observation cannot follow ingestion")


SCHEMA = """
CREATE TABLE IF NOT EXISTS observations (
 id INTEGER PRIMARY KEY, room TEXT NOT NULL, device TEXT NOT NULL,
 source TEXT NOT NULL, kind TEXT NOT NULL, run TEXT NOT NULL,
 metric TEXT NOT NULL, value REAL, unit TEXT NOT NULL,
 observed_at TEXT NOT NULL, ingested_at TEXT NOT NULL, quality TEXT NOT NULL,
 UNIQUE(room, device, source, kind, run, metric, observed_at),
 CHECK ((value IS NULL AND quality='missing') OR (value IS NOT NULL AND quality!='missing'))
);
"""


def initialize(path: Path):
    with closing(sqlite3.connect(path)) as conn, conn:
        conn.executescript(SCHEMA)


def ingest(path: Path, observations: list[Observation]):
    """Trusted ingestion only; duplicate stream timestamps reject the entire batch."""
    with closing(sqlite3.connect(path)) as conn, conn:
        conn.executemany("""INSERT INTO observations
        (room,device,source,kind,run,metric,value,unit,observed_at,ingested_at,quality)
        VALUES (?,?,?,?,?,?,?,?,?,?,?)""", [(*o.stream.params(), o.metric, o.value, o.unit,
            o.observed_at, o.ingested_at, o.quality) for o in observations])


class EvidenceTools:
    """Fixed stream and DB path supplied by trusted application, never by LLM."""
    def __init__(self, path: Path, stream: Stream, snapshot_at: str):
        self.path = Path(path).resolve()
        self.stream = stream
        self.snapshot_at = utc(snapshot_at)

    def _rows(self, metric, start, end, limit, descending=False):
        if metric not in UNITS:
            raise ValueError("Unknown metric")
        order = "DESC" if descending else "ASC"
        with closing(sqlite3.connect(self.path.as_uri() + "?mode=ro", uri=True)) as conn:
            conn.row_factory = sqlite3.Row
            return [dict(r) for r in conn.execute(f"""SELECT id,value,unit,observed_at,ingested_at,quality
                FROM observations WHERE room=? AND device=? AND source=? AND kind=? AND run=?
                AND metric=? AND observed_at>=? AND observed_at<=? AND ingested_at<=?
                ORDER BY observed_at {order} LIMIT ?""", (*self.stream.params(), metric,
                start, end, min(end, self.snapshot_at) if self.stream.kind == "live" else self.snapshot_at, limit))]

    def _base(self, metric):
        return {"stream": asdict(self.stream), "metric": metric, "unit": UNITS[metric],
                "snapshot_at": self.snapshot_at, "is_live": self.stream.kind == "live"}

    def latest(self, metric: str, as_of: str, max_age_seconds: int = 300):
        end = utc(as_of)
        if type(max_age_seconds) is not int or not 1 <= max_age_seconds <= 86400:
            raise ValueError("Freshness policy must be 1..86400 seconds")
        if end > self.snapshot_at:
            raise ValueError("Evaluation time exceeds snapshot")
        rows = self._rows(metric, "", end, 1, descending=True)
        result = {**self._base(metric), "as_of": end, "max_age_seconds": max_age_seconds,
                  "value": None, "status": "missing", "observation": None, "age_seconds": None}
        if not rows:
            return result
        row = rows[0]
        age = (datetime.fromisoformat(end) - datetime.fromisoformat(row["observed_at"])).total_seconds()
        status = row["quality"] if row["quality"] != "valid" else ("stale" if age > max_age_seconds else "available")
        result.update(status=status, observation={k: v for k, v in row.items() if k != "value"}, age_seconds=age)
        if status == "available":
            result["value"] = row["value"]
        return result

    def window(self, metric: str, start: str, end: str, cadence_seconds: int):
        """Strict grid of interval-ending samples in (start,end]; no interpolation."""
        start, end = utc(start), utc(end)
        a, b = datetime.fromisoformat(start), datetime.fromisoformat(end)
        duration = (b - a).total_seconds()
        if (type(cadence_seconds) is not int or cadence_seconds <= 0 or duration <= 0
                or duration > 86400 or duration % cadence_seconds or duration / cadence_seconds > 1440
                or end > self.snapshot_at):
            raise ValueError("Require aligned window <=24h, <=1440 slots, within snapshot")
        expected = int(duration / cadence_seconds)
        grid = {(a + timedelta(seconds=i * cadence_seconds)).isoformat(timespec="microseconds")
                for i in range(1, expected + 1)}
        # Bound result size even if off-grid readings are numerous.
        rows = self._rows(metric, (a + timedelta(microseconds=1)).isoformat(timespec="microseconds"), end, 1441)
        good = [r for r in rows if r["quality"] == "valid" and r["observed_at"] in grid]
        complete = len(good) == expected and len(rows) == expected
        result = {**self._base(metric), "start": start, "end": end, "cadence_seconds": cadence_seconds,
                  "expected_count": expected, "valid_count": len(good), "coverage": len(good)/expected,
                  "status": "available" if complete else "insufficient", "mean": None,
                  "min": None, "max": None, "evidence_ids": [r["id"] for r in good],
                  "interpretation": "Arithmetic sample summary only; not a compliance or exposure verdict."}
        if complete:
            values = [r["value"] for r in good]
            result.update(mean=fsum(v / expected for v in values), min=min(values), max=max(values))
        return result
