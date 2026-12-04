"""Local USB serial bench capture; no hosted APIs or experimental replay access."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from backend.app.telemetry.store import Observation, Stream, UNITS, initialize, ingest

METRICS = ("temperature", "humidity", "illuminance")


def decode(raw):
    if len(raw) > 512 or not raw.endswith(b"\n"):
        raise ValueError("Oversized or incomplete serial packet")
    def unique(pairs):
        out = {}
        for k, v in pairs:
            if k in out:
                raise ValueError("Duplicate field")
            out[k] = v
        return out
    packet = json.loads(raw, object_pairs_hook=unique)
    if not isinstance(packet, dict) or set(packet) != {"schema", "seq", "uptime_ms", *METRICS}:
        raise ValueError("Unexpected packet fields")
    if type(packet["schema"]) is not int or packet["schema"] != 1:
        raise ValueError("Unexpected schema")
    for k in ("seq", "uptime_ms"):
        if type(packet[k]) is not int or not 0 <= packet[k] <= 0xffffffff:
            raise ValueError("Invalid counter")
    return packet


def observations(packet, stream, received):
    # Host receive time, not synchronized sensor acquisition time.
    return [Observation(stream, m, packet[m], UNITS[m], received, received,
                        "missing" if packet[m] is None else "valid") for m in METRICS]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--port", required=True)
    p.add_argument("--room", required=True)
    p.add_argument("--device", default="esp32-bench-01")
    p.add_argument("--samples", type=int, default=12)
    a = p.parse_args()
    if not 1 <= a.samples <= 360:
        p.error("samples must be 1..360")
    import serial
    from serial import SerialException
    run = "bench-" + uuid4().hex
    stream = Stream(a.room, a.device, "usb_serial_host_receipt", "live", run)
    folder = ROOT / "data" / "processed" / "live_bench"
    folder.mkdir(parents=True, exist_ok=True)
    db = folder / (run + ".sqlite")
    initialize(db)
    accepted = 0
    previous = None
    try:
        with serial.Serial(a.port, 115200, timeout=15) as port:
            port.reset_input_buffer()
            while accepted < a.samples:
                raw = port.read_until(b"\n", 513)
                received = datetime.now(timezone.utc).isoformat()
                if not raw:
                    raise ValueError("Serial read timeout")
                if not raw.lstrip().startswith(b"{") and previous is None:
                    continue
                packet = decode(raw)
                if previous is not None and (packet["seq"] != previous["seq"] + 1
                        or packet["uptime_ms"] <= previous["uptime_ms"]):
                    raise ValueError("Sequence discontinuity or device reset")
                obs = observations(packet, stream, received)
                ingest(db, obs)
                accepted += 1
                previous = packet
                print(json.dumps({"sample": accepted, "received_utc": received,
                    "readings": {m: packet[m] for m in METRICS}}), flush=True)
    except (ValueError, OSError, SerialException, KeyboardInterrupt) as exc:
        print(json.dumps({"result": "STOP", "accepted": accepted, "reason": type(exc).__name__,
                          "run": run, "database": str(db)}))
        return 1
    print(json.dumps({"result": "CAPTURE_COMPLETE", "accepted": accepted,
        "run": run, "database": str(db), "timestamp_basis": "host_receipt",
        "calibrated": False, "hosted_requests": 0}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
