"""Offline latest-reading LangGraph demonstration on a selected physical bench capture.

No hosted planning, semantic retrieval, generation, guideline assessments or alerts.
Never import a held-out replay dataset into this demonstration.
"""
import argparse
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from backend.app.ai.phase3a import Request, build_graph
from backend.app.telemetry.store import EvidenceTools, Stream, utc
from frontend.bench_dashboard import read_capture

METRICS = ("temperature", "humidity", "illuminance", "co2", "pm25", "pm10")


@dataclass(frozen=True)
class PhysicalBinding:
    tools: EvidenceTools
    end: str
    database_sha256: str
    time_basis: str

    def provenance(self):
        return {"stream": asdict(self.tools.stream),
                "snapshot_at": self.tools.snapshot_at,
                "as_of": self.end, "time_basis": self.time_basis,
                "database_sha256": self.database_sha256,
                "purpose": "physical bench capture; not historical replay",
                "timestamp_basis": "host_receipt",
                "calibrated": False}


def bind_capture(path, at, now=None):
    if at not in ("capture", "current"):
        raise ValueError("Unsupported time basis")
    path = Path(path).resolve(strict=True)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    identity, grouped = read_capture(path)
    last = max(utc(t) for rows in grouped.values() for t, _, _ in rows)
    snapshot = utc(now or datetime.now(timezone.utc).isoformat())
    if last > snapshot:
        raise ValueError("Capture timestamp exceeds current snapshot")
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError("Capture changed during binding")
    return PhysicalBinding(EvidenceTools(path, Stream(*identity), snapshot),
                           last if at == "capture" else snapshot, digest, at)


def query(binding, metric):
    if metric not in METRICS:
        raise ValueError("Unsupported metric")
    request = Request("latest", metric)
    def no_retrieval(_):
        raise RuntimeError("Guideline retrieval not enabled in this demo")
    result = build_graph(binding, request, no_retrieval, {}).invoke({})["result"]
    # The reused Phase 3A graph has a replay-specific descriptive limitations string.
    # Replace only that presentation field; do not alter its plan, evidence or gate.
    result["limitations"] = ("Sensor-reported, uncalibrated bench measurements; host receipt timestamps; "
                             "latest-reading evidence only, no guideline retrieval, LLM generation, "
                             "regulatory assessment or safety verdict.")
    if hashlib.sha256(binding.tools.path.read_bytes()).hexdigest() != binding.database_sha256:
        raise ValueError("Capture changed during query")
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--db", required=True, type=Path)
    args = p.parse_args()
    now = datetime.now(timezone.utc).isoformat()
    for at in ("capture", "current"):
        binding = bind_capture(args.db, at, now)
        print(at.upper())
        for metric in METRICS:
            result = query(binding, metric)
            e = result["evidence"].get("latest", {})
            print(json.dumps({"metric": metric, "status": e.get("status"),
                  "value": e.get("value"), "unit": e.get("unit"),
                  "abstained": result["abstained"], "reasons": result["reasons"],
                  "tool_trace": result["tool_trace"],
                  "available_evidence_ids": result["available_evidence_ids"]}))
    print(json.dumps({"graph_invocations": 12, "hosted_requests": 0,
                      "mode": "offline_latest_evidence_only",
                      "scientific_evaluation": False}))


if __name__ == "__main__":
    main()
