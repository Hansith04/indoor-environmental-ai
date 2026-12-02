"""Trusted Phase 4A snapshot preparation, NOT an experiment. No provider calls."""
import argparse
import csv
import hashlib
import io
import json
import sqlite3
import sys
import tempfile
from contextlib import closing
from datetime import datetime, timedelta, timezone
from pathlib import Path

from check_phase4_sampling import (
    EXPECTED, SHA256, STRATA, ROOT, START, END, STEP, SLOTS, METRICS,
    eligible, masks, month_boundary, require,
)
from profile_urbino_windows import screened, CORE

sys.path.insert(0, str(ROOT))
from backend.app.ai.phase3a import DOI, SOURCE_HASHES, Request
from backend.app.ai.phase4_binding import (
    RUN, FULL, REDUCED, bind_evaluation, validate_case_request,
)
from backend.app.telemetry.store import Observation, Stream, UNITS, ingest, initialize, utc

SEED = "20261202"
MAP = {m: "pm25" if m == "pm2.5" else m for m in CORE}
COUNTS = {
    "olivetti": (59, 183, 27, 142, 147, 157),
    "turing": (59, 172, 37, 54, 50, 52),
    "von_neumann": (57, 183, 26, 58, 58, 53),
}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def select_block(data, room, stratum):
    kind, first, last, width = stratum
    lo = (max(month_boundary(first), START + timedelta(days=1)) - START) // STEP
    hi = (month_boundary(last) - START) // STEP
    candidates = []
    for i in range(lo, hi-width+1, width):
        if eligible(kind, *(m[i:i+width] for m in data)):
            end = utc((START + (i+width)*STEP).isoformat())
            rank = digest(f"{SEED}|{room}|{kind}|{end}".encode("utf-8"))
            candidates.append((rank, end, i))
    require(bool(candidates), "Empty selection stratum")
    rank, end, i = min(candidates)
    return i, width, len(candidates)


def selected_rows(path, blocks):
    """Re-read pinned source bytes; return only original rows in selected blocks."""
    raw = path.read_bytes()
    require(digest(raw) == SHA256[path.name], "Source SHA256 mismatch")
    require(hashlib.md5(raw, usedforsecurity=False).hexdigest() == EXPECTED[path.name],
            "Publisher MD5 mismatch")
    slots = {i: kind for kind, (start, width) in blocks.items()
             for i in range(start, start+width)}
    require(len(slots) == sum(width for _, width in blocks.values()), "Overlapping blocks")
    result = {kind: {} for kind in blocks}
    with io.StringIO(raw.decode("utf-8-sig"), newline="") as handle:
        reader = csv.DictReader(handle, strict=True)
        require(reader.fieldnames == ["timestamp", *METRICS], "Source schema mismatch")
        for row in reader:
            t = datetime.fromisoformat(row["timestamp"]).astimezone(timezone.utc)
            i = (t-START)//STEP - 1
            if i not in slots:
                continue
            kind = slots[i]
            require(i not in result[kind], "Duplicate selected timestamp")
            result[kind][i] = row
    return result


def records(rows, room, kind, start, width, snapshot):
    """Recheck eligibility on selected raw rows and preserve quality status."""
    present, joint, pm25, pm10 = (bytearray(width) for _ in range(4))
    observations = []
    stream = Stream(room, "published-classroom-stream", DOI, "replay", RUN + ":" + room + "--" + kind)
    for i, row in sorted(rows.items()):
        require(start <= i < start+width, "Source row outside case")
        local = i-start
        quality = screened(row)
        present[local] = 1
        joint[local] = all(quality.values())
        pm25[local], pm10[local] = quality["pm2.5"], quality["pm10"]
        t = utc(row["timestamp"])
        require(t == utc((START + (i+1)*STEP).isoformat()), "Source time mismatch")
        for raw_metric in CORE:
            metric = MAP[raw_metric]
            value = float(row[raw_metric])
            # Published screen failures retain the original numeric value as suspect.
            # If an original value violates schema physical bounds, fail rather than invent.
            observations.append(Observation(
                stream, metric, value, UNITS[metric], t, snapshot,
                "valid" if quality[raw_metric] else "suspect",
            ))
    require(eligible(kind, present, joint, pm25, pm10), "Selected block no longer eligible")
    return observations


def readback(path):
    with closing(sqlite3.connect(path.as_uri()+"?mode=ro", uri=True)) as conn:
        return conn.execute("""SELECT room,device,source,kind,run,metric,value,unit,
                            observed_at,ingested_at,quality FROM observations
                            ORDER BY metric,observed_at""").fetchall()


def expected_rows(observations):
    return sorted([(*o.stream.params(), o.metric, o.value, o.unit, o.observed_at,
                    o.ingested_at, o.quality) for o in observations],
                  key=lambda r: (r[5], r[8]))


def write_pair(root, room, kind, start, width, rows, snapshot):
    case = room + "--" + kind
    a = utc((START + start*STEP).isoformat())
    b = utc((START + (start+width)*STEP).isoformat())
    obs = records(rows, room, kind, start, width, snapshot)
    actual = {}
    pins = {}
    for condition, allowed in (("full", FULL), ("reduced", REDUCED)):
        chosen = [o for o in obs if o.metric in allowed]
        folder = root / condition / case
        folder.mkdir(parents=True)
        db = folder / "observations.sqlite"
        initialize(db)
        ingest(db, chosen)
        actual[condition] = readback(db)
        require(actual[condition] == expected_rows(chosen), "SQLite/raw source disagreement")
        manifest = dict(version=1, case_id=case, condition=condition, room=room,
                        stratum=kind, run=RUN, doi=DOI,
                        source_sha256=SOURCE_HASHES[room], database_sha256=digest(db.read_bytes()),
                        start_exclusive=a, end_inclusive=b, snapshot_at=snapshot,
                        cadence_seconds=300, source_slots=len(rows))
        p = folder / "manifest.json"
        p.write_text(json.dumps(manifest, indent=2, sort_keys=True)+"\n", encoding="utf-8")
        pins[condition] = digest(p.read_bytes())
        binding = bind_evaluation(root, condition, case, pins[condition])
        require(binding.start == a and binding.end == b, "Binding interval mismatch")
        # Verify deterministic evidence statuses, not AI predictions. No values exported.
        shared = {"olivetti":"temperature", "turing":"humidity", "von_neumann":"temperature"}[room]
        pollutant = {"olivetti":"co2", "turing":"pm25", "von_neumann":"pm10"}[room]
        intent, metric, hours = {
            "assessment24": ("assessment", "pm25", 24),
            "assessment8": ("assessment", "pm10", 8),
            "stale_latest": ("latest", shared, 1),
            "numeric_shared": ("window", shared, 1),
            "numeric_pollutant": ("window", pollutant, 1),
            "masked_latest": ("latest", pollutant, 1),
        }[kind]
        req = Request(intent, metric, hours)
        validate_case_request(binding, req)
        evidence = (binding.tools.latest(metric, b) if intent == "latest"
                    else binding.tools.window(metric, a, b, 300))
        expected_status = (
            "insufficient" if intent == "assessment" or
            (kind == "numeric_pollutant" and condition == "reduced") else
            "stale" if kind == "stale_latest" else
            "missing" if kind == "masked_latest" and condition == "reduced" else
            "available"
        )
        require(evidence["status"] == expected_status, "Unexpected evidence status")
        if expected_status != "available":
            require(evidence.get("value") is None and evidence.get("mean") is None
                    and evidence.get("min") is None and evidence.get("max") is None,
                    "Unavailable evidence leaked a value")
    require(actual["reduced"] == [r for r in actual["full"] if r[5] in REDUCED],
            "Paired shared values or metadata differ")
    return pins, len(actual["full"]), len(actual["reduced"])


def self_test():
    width = 12
    lo = (datetime(2024, 7, 1, tzinfo=timezone.utc)-START)//STEP
    data = bytearray(SLOTS)
    for i in (lo, lo+12):
        data[i:i+12] = bytes([1])*12
    stratum = ("numeric_shared", 7, 9, 12)
    selected, size, count = select_block((data,)*4, "olivetti", stratum)
    expected = min((lo, lo+12), key=lambda i: (
        digest(f"{SEED}|olivetti|numeric_shared|{utc((START+(i+12)*STEP).isoformat())}".encode()),
        i))
    require((selected, size, count) == (expected, 12, 2), "Synthetic selection failed")
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        stamp = utc("2026-12-02T00:00:00Z")
        def make(start, slots):
            return {start+i: dict(timestamp=utc((START+(start+i+1)*STEP).isoformat()),
                                  temperature="23", humidity="50", co2="500",
                                  **{"pm2.5":"4", "pm10":"5"}) for i in slots}
        for kind, start, width, slots in (
            ("numeric_shared", lo, 12, range(12)),
            ("numeric_pollutant", (datetime(2024,9,1,tzinfo=timezone.utc)-START)//STEP, 12, range(12)),
            ("masked_latest", (datetime(2024,11,1,tzinfo=timezone.utc)-START)//STEP, 12, range(12)),
            ("stale_latest", (datetime(2024,5,1,tzinfo=timezone.utc)-START)//STEP, 12, range(10)),
            ("assessment24", 288, 288, (0, 1, 3, 287)),
            ("assessment8", (datetime(2024,3,1,tzinfo=timezone.utc)-START)//STEP, 96, (0, 3, 95)),
        ):
            rows = make(start, slots)
            pins, f, r = write_pair(root, "olivetti", kind, start, width, rows, stamp)
            require(set(pins) == {"full", "reduced"} and f == len(rows)*5 and r == len(rows)*2,
                    "Synthetic pair check failed")
    print("Synthetic selection and six paired snapshot cases: PASS")


def prepare():
    parent = ROOT / "data" / "replay"
    output = parent / RUN
    require(not output.exists() and not output.is_symlink(), "Refusing existing evaluation snapshot")
    snapshot = utc(datetime.now(timezone.utc).isoformat())
    pins = {"full": {}, "reduced": {}}
    totals = {"full": 0, "reduced": 0}
    with tempfile.TemporaryDirectory(dir=parent) as tmp:
        stage = Path(tmp) / RUN
        stage.mkdir()
        for room, counts in COUNTS.items():
            path = ROOT / "data" / "raw" / "urbino" / f"{room}.csv"
            data = masks(path)
            blocks = {}
            for stratum, prior in zip(STRATA, counts, strict=True):
                i, width, count = select_block(data, room, stratum)
                require(count == prior, "Feasibility count changed")
                blocks[stratum[0]] = (i, width)
            rows = selected_rows(path, blocks)
            for kind, (start, width) in blocks.items():
                original = data[0][start:start+width]
                require(set(rows[kind]) == {start+j for j, v in enumerate(original) if v},
                        "Selected rows do not match original presence mask")
                pair, f, r = write_pair(stage, room, kind, start, width, rows[kind], snapshot)
                case = room + "--" + kind
                for condition, pin in pair.items():
                    pins[condition][case] = pin
                totals["full"] += f
                totals["reduced"] += r
        require(all(len(p) == 18 for p in pins.values()), "Incorrect case count")
        # Trusted operator metadata, not exposed to evaluated model. Not final freeze.
        pinfile = stage / "preparation_pins.json"
        pinfile.write_text(json.dumps(dict(run=RUN, seed=SEED, snapshot_at=snapshot,
                                          purpose="preparation only; not protocol freeze",
                                          manifest_sha256=pins), sort_keys=True, indent=2)+"\n",
                           encoding="utf-8")
        pin_hash = digest(pinfile.read_bytes())
        require(not output.exists() and not output.is_symlink(), "Output already exists")
        stage.rename(output)
    print(json.dumps(dict(result="PASS", purpose="evaluation preparation only",
                          case_pairs=18, databases=36, manifests=36, rows=totals,
                          preparation_pins_sha256=pin_hash, hosted_requests=0,
                          scientific_evaluation=False), indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
    else:
        prepare()


if __name__ == "__main__":
    main()
