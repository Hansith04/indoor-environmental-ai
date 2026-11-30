"""Profile exact-grid replay feasibility; no observations are altered or exported."""
import argparse
import csv
import hashlib
import json
import math
from datetime import datetime, timedelta, timezone

from audit_urbino_quality import ROOT, START, END, STEP, SLOTS, METRICS, CAPS
from audit_urbino import EXPECTED

CORE = ("temperature", "humidity", "co2", "pm2.5", "pm10")
WINDOWS = (1, 12, 96, 288)


def screened(row):
    """Conservative candidate screen, not proof of calibration."""
    values = {m: float(row[m]) for m in CORE}
    valid = {m: math.isfinite(v) and v < CAPS[m] and
             (v >= -273.15 if m == "temperature" else v >= 0)
             for m, v in values.items()}
    if values["humidity"] > 100:
        valid["humidity"] = False
    if values["pm2.5"] > values["pm10"]:
        valid["pm2.5"] = valid["pm10"] = False
    return valid


def summarize(mask):
    """Mask index zero is the first interval-ending slot, START + STEP."""
    counts = {n: 0 for n in WINDOWS}
    disjoint = {n: 0 for n in WINDOWS}
    examples = {n: [] for n in WINDOWS}
    longest = run = 0
    for i, good in enumerate(mask, 1):
        if not good:
            run = 0
            continue
        run += 1
        longest = max(longest, run)
        for n in WINDOWS:
            if run >= n:
                counts[n] += 1
                if run % n == 0:
                    disjoint[n] += 1
                if len(examples[n]) < 2:
                    examples[n].append({
                        "start_exclusive_utc": (START + (i-n)*STEP).isoformat(),
                        "end_inclusive_utc": (START + i*STEP).isoformat(),
                    })
    return {
        "eligible_slots": sum(mask),
        "longest_consecutive_slots": longest,
        "windows": {str(n*5): {"required_slots": n,
                                "rolling_count": counts[n],
                                "nonoverlapping_count": disjoint[n],
                                "first_two_candidate_windows": examples[n]}
                    for n in WINDOWS},
    }


def profile(path, expected_md5):
    raw = path.read_bytes()
    if hashlib.md5(raw, usedforsecurity=False).hexdigest() != expected_md5:
        raise ValueError(f"Checksum mismatch: {path.name}")
    present = bytearray(SLOTS)
    masks = {m: bytearray(SLOTS) for m in CORE}
    joint = bytearray(SLOTS)
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle, strict=True)
        if reader.fieldnames != ["timestamp", *METRICS]:
            raise ValueError(f"Unexpected schema: {path.name}")
        for row in reader:
            if None in row or any(v is None for v in row.values()):
                raise ValueError(f"Malformed row: {path.name}")
            t = datetime.fromisoformat(row["timestamp"])
            if t.utcoffset() is None:
                raise ValueError(f"Naive timestamp: {path.name}")
            t = t.astimezone(timezone.utc)
            if not START < t <= END or (t-START) % STEP != timedelta(0):
                raise ValueError(f"Timestamp outside expected grid: {path.name}")
            i = (t-START)//STEP - 1
            if present[i]:
                raise ValueError(f"Duplicate timestamp: {path.name}")
            present[i] = 1
            valid = screened(row)
            for m, good in valid.items():
                masks[m][i] = good
            joint[i] = all(valid.values())
    return {"file": path.name,
            "sha256": hashlib.sha256(raw).hexdigest(),
            "timestamp_only": summarize(present),
            "all_five_screened": summarize(joint),
            "per_metric_screened": {m: summarize(mask) for m, mask in masks.items()}}


def self_test():
    # Synthetic masks only; no actual environmental observations.
    result = summarize([1]*12 + [0] + [1]*13)
    assert result["longest_consecutive_slots"] == 13
    assert result["windows"]["60"]["rolling_count"] == 3
    assert result["windows"]["60"]["nonoverlapping_count"] == 2
    assert result["windows"]["60"]["first_two_candidate_windows"][0] == {
        "start_exclusive_utc": START.isoformat(),
        "end_inclusive_utc": (START + 12*STEP).isoformat()}
    assert summarize([1]*288)["windows"]["1440"]["rolling_count"] == 1
    assert summarize([0]*288)["windows"]["1440"]["rolling_count"] == 0
    row = dict(zip(CORE, (23, 40, 5000, 4, 4)))
    valid = screened(row)
    assert not valid["co2"] and valid["pm2.5"] and valid["pm10"]
    row["pm2.5"] = 5
    valid = screened(row)
    assert not valid["pm2.5"] and not valid["pm10"]
    row["temperature"] = -5
    assert screened(row)["temperature"]
    print("Synthetic window profiler self-test: PASS")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
    else:
        folder = ROOT / "data" / "raw" / "urbino"
        print(json.dumps({
            "doi": "10.5281/zenodo.17487080",
            "cadence_seconds": 300,
            "window_keys_are_minutes": True,
            "limitations": "Screening is provisional, not calibration. Rolling counts overlap; nonoverlapping counts are greedy within each run, not independent samples. Examples are development candidates only. No averaging, imputation, or replay snapshot created.",
            "files": [profile(folder/name, digest) for name, digest in EXPECTED.items()],
        }, indent=2))
