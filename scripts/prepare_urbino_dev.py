"""Build matched, DEVELOPMENT ONLY replay SQLite stores from three audited one-hour windows."""
import csv
import hashlib
import json
import sqlite3
import sys
import tempfile
from contextlib import closing
from dataclasses import asdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from audit_urbino import EXPECTED
from audit_urbino_quality import METRICS
from profile_urbino_windows import screened, CORE
from backend.app.telemetry.store import Stream, Observation, EvidenceTools, UNITS, initialize, ingest, utc

DOI = "10.5281/zenodo.17487080"
WINDOWS = {
    "olivetti": ("00:35", "01:35", "7fa8aeb35e36da38b4591178510c856cdfacc05f913fb240c91d92903ff74e23"),
    "turing": ("00:00", "01:00", "db703db04b098301ecd9455f2ebffcda1b79f4c9aff1bafe01d52d5bec5fe430"),
    "von_neumann": ("00:15", "01:15", "452dd54f190c61fceeb6e347314acdaac72ddf9df4fbce48dcd17cb977733a3c"),
}
MAP = {m: ("pm25" if m == "pm2.5" else m) for m in CORE}
REDUCED = ("temperature", "humidity")
RUN = "urbino-v1-development-01"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_window(path, start, end, sha):
    raw = path.read_bytes()
    require(hashlib.md5(raw, usedforsecurity=False).hexdigest() == EXPECTED[path.name],
            f"Publisher MD5 mismatch: {path.name}")
    require(hashlib.sha256(raw).hexdigest() == sha, f"SHA256 mismatch: {path.name}")
    grid = {utc((datetime.fromisoformat(start) + timedelta(minutes=5*i)).isoformat())
            for i in range(1, 13)}
    require(max(grid) == end, "Expected one-hour interval")
    rows = {}
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle, strict=True)
        require(reader.fieldnames == ["timestamp", *METRICS], "Unexpected schema")
        for row in reader:
            t = utc(row["timestamp"])
            if start < t <= end:
                require(t in grid and t not in rows, "Off-grid or duplicate observation")
                require(all(screened(row).values()), "Selected window fails quality screen")
                rows[t] = {MAP[m]: float(row[m]) for m in CORE}
    require(set(rows) == grid, f"Incomplete candidate: {path.name}")
    return rows


def sql_rows(path):
    with closing(sqlite3.connect(path.resolve().as_uri()+"?mode=ro", uri=True)) as conn:
        return conn.execute("SELECT room,metric,observed_at,value,unit,quality FROM observations ORDER BY room,metric,observed_at").fetchall()


def main():
    parent = ROOT / "data" / "replay"
    parent.mkdir(parents=True, exist_ok=True)
    output = parent / RUN
    require(not output.exists(), f"Refusing overwrite: {output}")
    stamp = utc(datetime.now(timezone.utc).isoformat())
    full, reduced, cases = [], [], []
    for room, (a, b, sha) in WINDOWS.items():
        start, end = (utc(f"2024-01-01T{x}:00+00:00") for x in (a,b))
        rows = read_window(ROOT/"data"/"raw"/"urbino"/f"{room}.csv", start, end, sha)
        stream = Stream(room, "published-classroom-stream", DOI, "replay", RUN)
        for t, values in sorted(rows.items()):
            for metric, value in values.items():
                obs = Observation(stream, metric, value, UNITS[metric], t, stamp)
                full.append(obs)
                if metric in REDUCED:
                    reduced.append(obs)
        cases.append({"stream": asdict(stream), "start_exclusive": start, "end_inclusive": end,
                      "source_file": f"{room}.csv", "source_sha256": sha, "expected_slots": 12})
    with tempfile.TemporaryDirectory(dir=parent) as tmp:
        stage = Path(tmp)/"snapshot"
        stage.mkdir()
        fdb, rdb = stage/"full.sqlite", stage/"reduced.sqlite"
        for db, observations in ((fdb,full),(rdb,reduced)):
            initialize(db)
            ingest(db, observations)
        frows, rrows = sql_rows(fdb), sql_rows(rdb)
        require(len(frows)==180 and len(rrows)==72, "Unexpected row counts")
        require(rrows==[r for r in frows if r[1] in REDUCED], "Mask leakage or mismatch")
        for case in cases:
            stream = Stream(**case["stream"])
            a,b = case["start_exclusive"],case["end_inclusive"]
            ft,rt = EvidenceTools(fdb,stream,stamp),EvidenceTools(rdb,stream,stamp)
            for metric in MAP.values():
                fw,rw = ft.window(metric,a,b,300),rt.window(metric,a,b,300)
                require(fw["status"]=="available" and fw["valid_count"]==12, "Full window unavailable")
                if metric in REDUCED:
                    require(rw["status"]=="available" and rw["mean"]==fw["mean"],"Shared summary mismatch")
                else:
                    require(rw["status"]=="insufficient" and rw["mean"] is None and rw["valid_count"]==0,
                            "Withheld metric leaked into window")
                    require(rt.latest(metric,b)["status"]=="missing" and rt.latest(metric,b)["value"] is None,
                            "Withheld metric leaked into latest")
        manifest = {"purpose":"development only; not held-out evaluation",
                    "doi":DOI,"license":"CC BY 4.0","provenance":"historical replay, not live",
                    "run":RUN,"snapshot_at":stamp,"cadence_seconds":300,
                    "cases":cases,"full_rows":len(frows),"reduced_rows":len(rrows),
                    "database_sha256":{db.name:hashlib.sha256(db.read_bytes()).hexdigest() for db in (fdb,rdb)},
                    "checks":{"full_window_available":True,"shared_metrics_equal":True,"masked_pollutants_absent":True},
                    "limitations":"Selected one-hour slices only. Do not use absence outside slice as source gap evidence; no calibration, compliance or held-out performance claim."}
        (stage/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
        require(not output.exists(), "Output already exists")
        stage.rename(output)
    print(json.dumps(manifest,indent=2))
    print("Development replay ingestion and mask isolation: PASS")


if __name__=="__main__":
    main()
