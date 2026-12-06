"""Synthetic fixture tests only; no real sensor or scientific performance claim."""
from pathlib import Path
import tempfile
import unittest
from physical_agent import bind_capture, query
from backend.app.telemetry.store import Stream, Observation, initialize, ingest

STAMP = "2026-12-06T00:00:00+00:00"
LATER = "2026-12-06T00:10:00+00:00"


class TestPhysicalAgent(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.path = Path(self.folder.name) / "fixture.sqlite"
        initialize(self.path)
        # Fixture intentionally exercises live-kind USB binding, not physical data.
        stream = Stream("synthetic-fixture", "fixture", "usb_serial_host_receipt",
                        "live", "synthetic-test")
        ingest(self.path, [Observation(stream, "temperature", 30.1, "degC", STAMP, STAMP)])

    def test_available(self):
        result = query(bind_capture(self.path, "capture", LATER), "temperature")
        self.assertFalse(result["abstained"])
        self.assertEqual(result["evidence"]["latest"]["value"], 30.1)
        self.assertEqual(result["tool_trace"], ["latest"])
        self.assertEqual(len(result["available_evidence_ids"]), 1)
        self.assertIsNone(result["answer"])

    def test_missing(self):
        result = query(bind_capture(self.path, "capture", LATER), "co2")
        self.assertTrue(result["abstained"])
        self.assertIn("missing", result["reasons"])
        self.assertIsNone(result["evidence"]["latest"]["value"])
        self.assertEqual(result["available_evidence_ids"], [])

    def test_stale(self):
        result = query(bind_capture(self.path, "current", LATER), "temperature")
        self.assertTrue(result["abstained"])
        self.assertIn("stale", result["reasons"])
        self.assertIsNone(result["evidence"]["latest"]["value"])
        self.assertEqual(result["available_evidence_ids"], [])

    def test_reject_unsupported_metric(self):
        with self.assertRaises(ValueError):
            query(bind_capture(self.path, "capture", LATER), "noise")


if __name__ == "__main__":
    unittest.main()
