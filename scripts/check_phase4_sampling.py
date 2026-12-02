"""Phase 4A candidate feasibility only. No case selection, values, dates or replay writes."""
import argparse
import csv
import hashlib
from datetime import datetime, timedelta, timezone
from pathlib import Path

from audit_urbino import EXPECTED
from audit_urbino_quality import ROOT, START, END, STEP, SLOTS, METRICS
from profile_urbino_windows import screened

SHA256 = {
    "olivetti.csv": "7fa8aeb35e36da38b4591178510c856cdfacc05f913fb240c91d92903ff74e23",
    "turing.csv": "db703db04b098301ecd9455f2ebffcda1b79f4c9aff1bafe01d52d5bec5fe430",
    "von_neumann.csv": "452dd54f190c61fceeb6e347314acdaac72ddf9df4fbce48dcd17cb977733a3c",
}
# Each stratum is disjoint in UTC and reserved before inspecting candidates.
STRATA = (
    ("assessment24", 1, 3, 288),
    ("assessment8", 3, 5, 96),
    ("stale_latest", 5, 7, 12),
    ("numeric_shared", 7, 9, 12),
    ("numeric_pollutant", 9, 11, 12),
    ("masked_latest", 11, 13, 12),
)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def masks(path):
    raw = path.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == SHA256[path.name], "Source SHA256 mismatch")
    require(hashlib.md5(raw, usedforsecurity=False).hexdigest() == EXPECTED[path.name],
            "Publisher MD5 mismatch")
    present, joint, pm25, pm10 = (bytearray(SLOTS) for _ in range(4))
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle, strict=True)
        require(reader.fieldnames == ["timestamp", *METRICS], "Unexpected schema")
        for row in reader:
            require(None not in row and all(v is not None for v in row.values()), "Malformed row")
            t = datetime.fromisoformat(row["timestamp"])
            require(t.utcoffset() is not None, "Naive timestamp")
            t = t.astimezone(timezone.utc)
            require(START < t <= END and (t - START) % STEP == timedelta(0), "Off-grid timestamp")
            i = (t - START) // STEP - 1
            require(not present[i], "Duplicate timestamp")
            valid = screened(row)
            present[i] = 1
            joint[i] = all(valid.values())
            pm25[i] = valid["pm2.5"]
            pm10[i] = valid["pm10"]
    return present, joint, pm25, pm10


def eligible(kind, present, joint, pm25, pm10):
    require(len(present) == len(joint) == len(pm25) == len(pm10) and len(present) > 0,
            "Invalid mask lengths")
    if kind == "assessment24":
        return 0 < sum(present) < len(present) and any(pm25)
    if kind == "assessment8":
        return 0 < sum(present) < len(present) and any(pm10)
    if kind == "stale_latest":
        # Last source row must be screened valid; at least 10 minutes old at reference time.
        if any(present[-2:]) or not any(present):
            return False
        last = max(i for i, v in enumerate(present) if v)
        return bool(joint[last])
    if kind in ("numeric_shared", "numeric_pollutant", "masked_latest"):
        return all(joint)
    raise ValueError("Unknown stratum")


def month_boundary(month):
    if month == 13:
        return END
    return datetime(2024, month, 1, tzinfo=timezone.utc)


def count_candidates(data, kind, first_month, end_month, width):
    start = max(month_boundary(first_month), START + timedelta(days=1))
    end = month_boundary(end_month)
    # Midnight-aligned blocks; all widths divide a UTC day. No Jan 1 development interval.
    lo, hi = (start - START) // STEP, (end - START) // STEP
    return sum(eligible(kind, *(m[i:i+width] for m in data))
               for i in range(lo, hi - width + 1, width))


def self_test():
    yes = bytes([1] * 12)
    assert eligible("numeric_shared", yes, yes, yes, yes)
    assert not eligible("numeric_pollutant", yes, yes[:-1]+b"\x00", yes, yes)
    stale = bytes([1] * 10 + [0, 0])
    assert eligible("stale_latest", stale, stale, stale, stale)
    assert not eligible("stale_latest", yes, yes, yes, yes)
    invalid = bytes([1] * 9 + [0, 0, 0])
    assert not eligible("stale_latest", stale, invalid, stale, stale)
    gap = bytes([1, 0] * 6)
    assert eligible("assessment24", gap, gap, gap, gap)
    assert not eligible("assessment8", yes, yes, yes, yes)
    assert not eligible("assessment24", gap, gap, bytes(12), gap)
    all_present = bytes([1]) * SLOTS
    assert count_candidates((all_present,)*4, "numeric_shared", 1, 2, 12) == 30 * 24
    print("Synthetic sampling feasibility self-test: PASS")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    results = []
    for name in SHA256:
        data = masks(ROOT / "data" / "raw" / "urbino" / name)
        for kind, first, end, width in STRATA:
            n = count_candidates(data, kind, first, end, width)
            results.append((Path(name).stem, kind, n))
    print("room stratum eligible_aligned_blocks")
    for row in results:
        print(*row)
    require(all(n > 0 for _, _, n in results), "At least one stratum has no eligible blocks")
    print("Sampling feasibility: PASS (counts only; no cases selected)")


if __name__ == "__main__":
    main()
