"""Local interactive evidence dashboard; no hosted calls or capture writes."""
import argparse
from datetime import datetime, timezone
from hashlib import sha256
from html import escape
from http.server import BaseHTTPRequestHandler, HTTPServer
from math import isfinite
from pathlib import Path
import sys
from urllib.parse import parse_qs, urlsplit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from frontend.bench_dashboard import read_capture, render
from frontend.evidence_dashboard import LABELS
from hardware.local_bridge.physical_agent import METRICS, bind_capture, query

UNITS = {"temperature": "degC", "humidity": "%RH", "illuminance": "lux",
         "co2": "ppm", "pm25": "ug/m3", "pm10": "ug/m3"}

def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()

def threshold_decision(result, operator, limit):
    if operator not in ("above", "below"):
        raise ValueError("Choose above or below")
    e = result["evidence"]["latest"]
    if limit is None:
        return "NOT CONFIGURED"
    if not isfinite(limit):
        raise ValueError("Threshold must be finite")
    if result["abstained"] or e["status"] != "available" or e["value"] is None:
        return "NOT EVALUATED — evidence unavailable"
    crossed = e["value"] > limit if operator == "above" else e["value"] < limit
    return "DEMO THRESHOLD TRIGGERED" if crossed else "DEMO THRESHOLD NOT TRIGGERED"

def inputs(raw):
    args = parse_qs(raw, keep_blank_values=True, strict_parsing=True,
                    max_num_fields=4)
    if set(args) != {"metric", "at", "operator", "limit"} or any(len(v) != 1 for v in args.values()):
        raise ValueError("Invalid query fields")
    metric, at, operator, value = (args[k][0] for k in ("metric", "at", "operator", "limit"))
    if metric not in METRICS or at not in ("capture", "current") or operator not in ("above", "below"):
        raise ValueError("Unsupported selection")
    limit = float(value) if value.strip() else None
    if limit is not None and not isfinite(limit):
        raise ValueError("Threshold must be finite")
    return metric, at, operator, limit

def build_page(path, pinned, selection=None, now=None):
    path = Path(path).resolve(strict=True)
    if digest(path) != pinned:
        raise ValueError("Selected capture changed")
    stream, grouped = read_capture(path)
    metric, at, operator, limit = selection or ("temperature", "capture", "above", None)
    h = lambda value: escape(str(value), quote=True)
    def option(value, label, selected):
        return f'<option value="{h(value)}"{" selected" if value == selected else ""}>{h(label)}</option>'
    form = f"""<div class="note"><h2>Interactive offline evidence query</h2>
    <p>Choose one metric and time basis. Each submission runs the actual local LangGraph latest-evidence path.
    Current means the server time when the query runs, not a continuous sensor feed.</p>
    <form method="get" action="/">
    <label>Metric <select name="metric">{''.join(option(m, LABELS[m] + ' (' + UNITS[m] + ')', metric) for m in METRICS)}</select></label>
    <label>Time basis <select name="at">{option('capture', 'Capture time (retrospective)', at)}{option('current', 'Current query time', at)}</select></label>
    <label>Demo rule <select name="operator">{option('above', 'Strictly above', operator)}{option('below', 'Strictly below', operator)}</select></label>
    <label>Optional limit in selected metric unit <input name="limit" type="number" step="any" value="{h('' if limit is None else limit)}"></label>
    <button type="submit">Evaluate evidence</button></form>
    <p>Blank limit disables the rule. Any limit entered is an operator-defined demonstration, not a regulatory, health or comfort standard.
    No external alerts are sent; equality does not trigger either strict rule.</p>"""
    if selection is None:
        decision = "<p>No query executed. Select evidence above.</p>"
    else:
        binding = bind_capture(path, at, now or datetime.now(timezone.utc).isoformat())
        if binding.database_sha256 != pinned:
            raise ValueError("Selected capture changed")
        result = query(binding, metric)
        if result["tool_trace"] != ["latest"]:
            raise ValueError("Unexpected tool trace")
        e = result["evidence"]["latest"]
        available = not result["abstained"] and e["status"] == "available" and e["value"] is not None
        value = f"{e['value']} {e['unit']}" if available else "WITHHELD"
        verdict = threshold_decision(result, operator, limit)
        reason = ", ".join(result["reasons"]) or "Evidence available"
        ids = ", ".join(result["available_evidence_ids"]) or "None"
        basis = "Retrospective capture-time demonstration" if at == "capture" else "Current query-time check"
        decision = f"""<h3>Evidence decision — {h(LABELS[metric])}</h3>
        <p><b>{h(basis)}</b> · As of {h(e['as_of'])} · Freshness policy: {h(e['max_age_seconds'])} seconds</p>
        <p class="value">{h(value)}</p><p>Status: {h(e['status'])} · Reason: {h(reason)}</p>
        <p>Observation receipt: {h((e.get('observation') or {}).get('observed_at', 'Unavailable'))}</p>
        <p>Tool trace: latest · Evidence IDs: {h(ids)}</p>
        <p>Configured rule: {h('None' if limit is None else operator + ' ' + str(limit) + ' ' + e['unit'])}</p>
        <p><b>{h(verdict)}</b></p>
        <p>Missing/stale/invalid evidence is a data-availability notice, never an environmental threshold result.
        A non-triggered rule is not evidence of safety.</p>"""
    if digest(path) != pinned:
        raise ValueError("Selected capture changed")
    panel = form + decision + f"<p>Capture SHA256: <small>{h(pinned)}</small></p><p>Hosted requests: 0 · Offline structured evidence only; no semantic retrieval or LLM generation.</p></div>"
    # Reuse the accepted stored-observation summary, separately labelled as recorded.
    return render(stream, grouped).replace("</header>", "</header>" + panel, 1)

def handler_for(path, pinned, port):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.headers.get("Host") not in (f"127.0.0.1:{port}", f"localhost:{port}"):
                self.send_error(403)
                return
            try:
                url = urlsplit(self.path)
                if url.path != "/" or url.netloc or url.scheme:
                    self.send_error(404)
                    return
                selection = inputs(url.query) if url.query else None
                page = build_page(path, pinned, selection)
            except ValueError:
                self.send_error(400, "Invalid query or capture changed")
                return
            except Exception:
                self.send_error(500, "Local evidence query failed")
                return
            data = page.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Security-Policy", "default-src 'none'; style-src 'unsafe-inline'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(data)
    return Handler

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", required=True, type=Path)
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    if not 1024 <= args.port <= 65535:
        parser.error("Port must be 1024..65535")
    path = args.db.resolve(strict=True)
    pinned = digest(path)
    build_page(path, pinned)
    with HTTPServer(("127.0.0.1", args.port), handler_for(path, pinned, args.port)) as server:
        print(f"Dashboard: http://127.0.0.1:{args.port}/", flush=True)
        print("Capture SHA256:", pinned, flush=True)
        print("Hosted requests: 0; Ctrl+C to stop", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("Dashboard stopped.")

if __name__ == "__main__":
    main()
