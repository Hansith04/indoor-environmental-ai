"""Synthetic tests only; no physical or scientific evaluation outcomes."""
from pathlib import Path
import tempfile
import unittest
from interactive_dashboard import build_page, digest, inputs, threshold_decision
from backend.app.telemetry.store import Stream, Observation, initialize, ingest

STAMP = "2026-12-06T00:00:00+00:00"
LATER = "2026-12-06T00:10:00+00:00"

class TestInteractiveDashboard(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "fixture.sqlite"
        initialize(self.path)
        stream = Stream("synthetic-fixture", "fixture", "usb_serial_host_receipt", "live", "fixture")
        ingest(self.path, [Observation(stream, "temperature", 30.1, "degC", STAMP, STAMP)])
        self.pin = digest(self.path)

    def page(self, metric, at, operator="above", limit=29):
        page = build_page(self.path, self.pin, (metric, at, operator, limit), LATER)
        self.assertEqual(digest(self.path), self.pin)
        return page

    def test_initial_page(self):
        page = build_page(self.path, self.pin)
        self.assertIn("No query executed", page)
        self.assertIn("Recorded bench capture, not a live feed", page)

    def test_capture_trigger(self):
        page = self.page("temperature", "capture")
        for value in ("DEMO THRESHOLD TRIGGERED", "30.1 degC", "telemetry:", "Retrospective capture-time", "Hosted requests: 0"):
            self.assertIn(value, page)

    def test_non_trigger_equality_and_disabled(self):
        self.assertIn("DEMO THRESHOLD NOT TRIGGERED", self.page("temperature", "capture", "above", 30.1))
        self.assertIn("DEMO THRESHOLD NOT TRIGGERED", self.page("temperature", "capture", "below", 29))
        self.assertIn("NOT CONFIGURED", self.page("temperature", "capture", "above", None))

    def test_missing(self):
        page = self.page("co2", "capture")
        self.assertIn("Status: missing", page)
        self.assertIn("WITHHELD", page)
        self.assertIn("NOT EVALUATED", page)
        self.assertNotIn("DEMO THRESHOLD TRIGGERED", page)

    def test_stale(self):
        page = self.page("temperature", "current")
        self.assertIn("Status: stale", page)
        self.assertIn("WITHHELD", page)
        self.assertIn("NOT EVALUATED", page)
        self.assertNotIn("DEMO THRESHOLD TRIGGERED", page)

    def test_invalid_inputs(self):
        self.assertEqual(inputs("metric=temperature&at=capture&operator=above&limit="),
                         ("temperature", "capture", "above", None))
        for raw in ("metric=noise&at=current&operator=above&limit=1",
                    "metric=temperature&at=current&operator=above&limit=nan",
                    "metric=temperature&at=current&operator=above&limit=inf",
                    "metric=temperature&at=current&operator=above&limit=1&limit=2",
                    "metric=temperature&at=current&operator=above"):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                inputs(raw)

    def test_capture_pin_mismatch(self):
        with self.assertRaises(ValueError):
            build_page(self.path, "0" * 64)

if __name__ == "__main__":
    unittest.main()
