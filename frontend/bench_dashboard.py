"""Offline, read-only dashboard for one explicitly selected physical bench capture."""
import argparse
from collections import defaultdict
from contextlib import closing
from datetime import datetime, timezone
from html import escape
from pathlib import Path
import sqlite3
from statistics import mean

METRICS = {"temperature": ("Temperature", "°C", "degC"),
           "humidity": ("Relative humidity", "%RH", "%RH"),
           "illuminance": ("Illuminance", "lux", "lux")}

def read_capture(path):
    path = Path(path).resolve(strict=True)
    if not path.is_file():
        raise ValueError("Capture file required")
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
        if db.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
            raise ValueError("Database integrity check failed")
        rows = db.execute("""SELECT room,device,source,kind,run,metric,unit,
            observed_at,value,quality FROM observations
            ORDER BY observed_at,metric""").fetchall()
    if not rows:
        raise ValueError("Empty capture")
    streams = {tuple(row[:5]) for row in rows}
    if len(streams) != 1:
        raise ValueError("Select exactly one capture stream")
    stream = next(iter(streams))
    if stream[2:4] != ("usb_serial_host_receipt", "live"):
        raise ValueError("Only physical USB bench captures accepted")
    grouped = defaultdict(list)
    for *_, metric, unit, stamp, value, quality in rows:
        if metric not in METRICS or unit != METRICS[metric][2]:
            raise ValueError("Unexpected metric or unit")
        grouped[metric].append((stamp, value, quality))
    return stream, grouped

def render(stream, grouped, evidence_panel=""):
    h = lambda s: escape(str(s))
    sections = []
    for key, (label, unit, _) in METRICS.items():
        rows = grouped.get(key, [])
        valid = [v for _, v, q in rows if q == "valid" and v is not None]
        last = rows[-1] if rows else None
        current = f"{last[1]:.2f} {unit}" if last and last[2] == "valid" and last[1] is not None else "Unavailable"
        stats = (f"Min {min(valid):.2f} · Max {max(valid):.2f} · Mean {mean(valid):.4f} {unit}"
                 if valid else "No valid measurements")
        cells = "".join(f"<tr><td>{h(t)}</td><td>{h(v) if v is not None else 'Unavailable'}</td><td>{h(q)}</td></tr>" for t,v,q in rows)
        sections.append(f"""<section><h2>{h(label)}</h2><p class="value">{h(current)}</p>
        <p>{h(stats)}</p><p>{len(valid)} of {len(rows)} stored observations valid</p>
        <details><summary>Observation records</summary><table><thead><tr><th>Host receipt UTC</th><th>{h(unit)}</th><th>Quality</th></tr></thead><tbody>{cells}</tbody></table></details></section>""")
    stamps = sorted({t for rows in grouped.values() for t,_,_ in rows})
    return f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
    <title>Indoor environmental monitoring | Bench capture</title>
    <style>body{{font:16px system-ui,sans-serif;background:#f4f7fa;color:#192a3b;max-width:1060px;margin:32px auto;padding:0 20px}}h1{{font-size:28px}}h2{{font-size:18px}}.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:16px}}section,.note{{background:white;border:1px solid #d6dfe7;border-radius:12px;padding:18px;margin:12px 0}}.value{{font-size:30px;font-weight:bold;color:#124c65}}table{{font-size:12px;border-collapse:collapse;overflow-wrap:anywhere;width:100%}}td,th{{padding:5px;text-align:left;border-bottom:1px solid #ddd}}summary{{cursor:pointer}}small{{overflow-wrap:anywhere}}</style>
    <header><small>PHYSICAL PROTOTYPE · OFFLINE SNAPSHOT</small><h1>Indoor environmental monitoring</h1>
    <p>Recorded bench capture, not a live feed. No regulatory or health assessment.</p></header>
    <div class="note"><b>Capture provenance</b><p>Room: {h(stream[0])} · Device: {h(stream[1])} · Source: {h(stream[2])}</p>
    <small>Run: {h(stream[4])}<br>First receipt: {h(stamps[0])} · Last receipt: {h(stamps[-1])}<br>
    {len(stamps)} distinct timestamps · {sum(map(len,grouped.values()))} stored observations</small></div>
    <div class="grid">{''.join(sections)}</div>
    <div class="note"><h2>Unavailable sensor measurements</h2><p>CO₂, PM2.5, PM10 and noise: not measured in this capture. No estimates or substitutions.</p>
    <p>Measurements are sensor-reported and uncalibrated. Timestamps are host receipt times. Summary statistics describe only the selected capture, not guideline averaging windows or room-wide exposure.</p>
    <p>Hosted Agentic RAG and threshold alerts are not connected to this dashboard yet.</p></div>{evidence_panel}</html>"""

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--db", required=True, type=Path)
    a = p.parse_args()
    stream, grouped = read_capture(a.db)
    output = a.db.resolve().with_suffix(".html")
    with output.open("x", encoding="utf-8") as f:
        f.write(render(stream, grouped))
    print("Dashboard:", output)
    print("Stored records:", sum(map(len, grouped.values())))
    print("Hosted requests: 0")

if __name__ == "__main__":
    main()
