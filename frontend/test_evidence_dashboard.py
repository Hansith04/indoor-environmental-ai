"""Synthetic integration fixture, never physical measurement evidence."""
import tempfile
import unittest
from pathlib import Path
from evidence_dashboard import build
from backend.app.telemetry.store import Stream, Observation, initialize, ingest

class TestEvidenceDashboard(unittest.TestCase):
    def test_snapshot_and_abstentions(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "fixture.sqlite"
            initialize(path)
            stamp = "2026-12-06T00:00:00+00:00"
            stream = Stream("synthetic-fixture", "fixture", "usb_serial_host_receipt", "live", "fixture")
            ingest(path, [Observation(stream, "temperature", 30.1, "degC", stamp, stamp)])
            page, results = build(path, "2026-12-06T00:10:00+00:00")
            self.assertEqual(len(results), 12)
            self.assertEqual(sum(r["abstained"] for _, r in results), 11)
            for text in ("Offline agent evidence decisions", "30.1 degC", "Withheld", "stale", "missing", "telemetry:", "not the time this page is opened"):
                self.assertIn(text, page)

if __name__ == "__main__":
    unittest.main()
