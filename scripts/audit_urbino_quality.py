"""Audit original Urbino timestamps and quality flags; no cleaning or replay creation."""
import csv
import hashlib
import json
import math
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

from audit_urbino import EXPECTED

ROOT = Path(__file__).resolve().parents[1]
START = datetime(2024, 1, 1, tzinfo=timezone.utc)
END = datetime(2025, 1, 1, tzinfo=timezone.utc)
STEP = timedelta(minutes=5)
SLOTS = (END - START) // STEP
METRICS = ("co2", "humidity", "noise", "pm10", "pm2.5", "temperature")
CAPS = {"co2": 5000, "humidity": 90, "pm10": 1000, "pm2.5": 1000, "temperature": 50}


def audit(path, expected_md5):
    raw = path.read_bytes()
    if hashlib.md5(raw, usedforsecurity=False).hexdigest() != expected_md5:
        raise ValueError(f"Publisher checksum mismatch: {path.name}")
    times = Counter()
    seen_values = {}
    conflicts = set()
    flags = Counter()
    previous = None
    rows = 0
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle, strict=True)
        if reader.fieldnames != ["timestamp", *METRICS]:
            raise ValueError(f"Unexpected schema: {path.name}")
        for row in reader:
            rows += 1
            if None in row or any(v is None for v in row.values()):
                raise ValueError(f"Malformed row: {path.name} line {rows + 1}")
            try:
                t = datetime.fromisoformat(row["timestamp"])
                if t.utcoffset() is None:
                    raise ValueError("naive timestamp")
                if t.utcoffset() != timedelta(0):
                    flags["nonzero_utc_offset_rows"] += 1
                t = t.astimezone(timezone.utc)
            except (TypeError, ValueError):
                flags["invalid_or_naive_timestamp_rows"] += 1
                continue
            values = tuple(float(row[m]) for m in METRICS)
            if not all(math.isfinite(v) for v in values):
                raise ValueError(f"Nonfinite numeric value: {path.name} line {rows + 1}")
            if previous is not None and t < previous:
                flags["out_of_order_rows"] += 1
            previous = t
            times[t] += 1
            if t in seen_values and seen_values[t] != values:
                conflicts.add(t)
            seen_values.setdefault(t, values)
            d = dict(zip(METRICS, values))
            for m, cap in CAPS.items():
                if d[m] == cap:
                    flags[f"{m}_at_publisher_cap"] += 1
                elif d[m] > cap:
                    flags[f"{m}_above_publisher_cap"] += 1
            for m in METRICS:
                if d[m] < 0:
                    flags[f"{m}_negative"] += 1
                if d[m] == 0:
                    flags[f"{m}_zero"] += 1
            if d["humidity"] > 100:
                flags["humidity_above_100"] += 1
            if d["pm2.5"] > d["pm10"]:
                flags["pm25_greater_than_pm10"] += 1
            if d["pm2.5"] == d["pm10"]:
                flags["pm25_equal_pm10"] += 1
            if d["noise"] > 0:
                flags["noise_positive_as_published"] += 1

    ordered = sorted(times)
    deltas = Counter((b - a).total_seconds() for a, b in zip(ordered, ordered[1:]))
    grid = {t for t in times if START < t <= END and (t - START) % STEP == timedelta(0)}
    outside = sum(not START < t <= END for t in times)
    off_grid = sum(START < t <= END and (t - START) % STEP != timedelta(0) for t in times)
    days = (END - START).days
    day_counts = Counter((t - START - timedelta(microseconds=1)).days for t in grid if times[t] == 1)
    complete = [str((START + timedelta(days=i)).date()) for i in range(days) if day_counts[i] == 288]
    # Grid candidates only: no assertion of sample averaging or valid sensor quality.
    return {
        "file": path.name, "publisher_md5_verified": True,
        "sha256": hashlib.sha256(raw).hexdigest(), "rows": rows,
        "unique_timestamps": len(times),
        "min_timestamp_utc": ordered[0].isoformat() if ordered else None,
        "max_timestamp_utc": ordered[-1].isoformat() if ordered else None,
        "duplicate_timestamp_extra_rows": sum(n - 1 for n in times.values()),
        "conflicting_timestamp_groups": len(conflicts),
        "delta_seconds_top_10": deltas.most_common(10),
        "max_gap_seconds": max(deltas, default=None),
        "five_minute_grid_hypothesis": {
            "expected_slots": SLOTS, "observed_unique_slots": len(grid),
            "missing_slots": SLOTS - len(grid),
            "outside_window_unique_timestamps": outside,
            "off_grid_unique_timestamps": off_grid,
            "complete_single_record_utc_days": len(complete),
            "first_10_candidate_days": complete[:10],
        },
        "flags": dict(sorted(flags.items())),
    }


if __name__ == "__main__":
    folder = ROOT / "data" / "raw" / "urbino"
    results = [audit(folder / name, digest) for name, digest in EXPECTED.items()]
    print(json.dumps({
        "doi": "10.5281/zenodo.17487080",
        "source": "public historical records, not local live data",
        "limitations": "Five-minute grid is a hypothesis; complete days are timestamp-only candidates. Cap flags are not proof of clipping. Noise excluded from quantitative assessment pending interpretation. Zero-count flags omitted. No corrections, resampling or interpolation applied.",
        "files": results,
    }, indent=2))
