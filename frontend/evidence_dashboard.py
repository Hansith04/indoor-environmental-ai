"""Render a recorded bench snapshot and actual offline LangGraph decisions."""
import argparse
from datetime import datetime, timezone
from html import escape
import hashlib
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from frontend.bench_dashboard import read_capture, render
from hardware.local_bridge.physical_agent import bind_capture, query, METRICS

LABELS = {"temperature": "Temperature", "humidity": "Humidity", "illuminance": "Illuminance",
          "co2": "CO₂", "pm25": "PM2.5", "pm10": "PM10"}

def panel(results):
    h = lambda x: escape(str(x))
    rows = []
    for label, result in results:
        e = result["evidence"].get("latest", {})
        metric = result["request"]["metric"]
        abstained = result["abstained"]
        value = "Withheld" if abstained or e.get("value") is None else f"{e['value']} {e['unit']}"
        reason = ", ".join(result["reasons"]) or "Evidence available"
        ids = ", ".join(result["available_evidence_ids"]) or "None"
        rows.append(f"<tr><td>{h(label)}</td><td>{h(LABELS[metric])}</td><td>{h(e.get('status','error'))}</td>"
                    f"<td>{h(value)}</td><td>{h(reason)}</td><td><details><summary>Trace</summary>"
                    f"<small>{h(', '.join(result['tool_trace']))}<br>{h(ids)}</small></details></td></tr>")
    checked = results[-1][1]["provenance"]["as_of"]
    return f"""<div class="note"><h2>Offline agent evidence decisions</h2>
    <p>Actual LangGraph results generated at {h(checked)} UTC. Current-time checks refer to that generation time, not the time this page is opened.</p>
    <p>Recorded capture-time results are retrospective. The workflow withholds missing or stale measurements; no hosted LLM, semantic retrieval, compliance judgement or alerts.</p>
    <table><thead><tr><th>Time basis</th><th>Metric</th><th>Status</th><th>Value</th><th>Reason</th><th>Evidence</th></tr></thead>
    <tbody>{''.join(rows)}</tbody></table></div>"""

def build(path, now=None):
    now = now or datetime.now(timezone.utc).isoformat()
    path = Path(path).resolve(strict=True)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    stream, grouped = read_capture(path)
    results = []
    for at in ("capture", "current"):
        binding = bind_capture(path, at, now)
        if binding.database_sha256 != digest:
            raise ValueError("Capture changed")
        for metric in METRICS:
            result = query(binding, metric)
            if result["tool_trace"] != ["latest"] or "latest" not in result["evidence"]:
                raise ValueError("Graph execution failed")
            results.append((at, result))
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError("Capture changed")
    return render(stream, grouped, panel(results)), results

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--db", required=True, type=Path)
    a = p.parse_args()
    page, results = build(a.db)
    output = a.db.resolve().with_suffix(".evidence.html")
    with output.open("x", encoding="utf-8") as f:
        f.write(page)
    print("Dashboard:", output)
    print("Graph invocations:", len(results))
    print("Abstentions:", sum(r["abstained"] for _, r in results))
    print("Hosted requests: 0")

if __name__ == "__main__":
    main()
