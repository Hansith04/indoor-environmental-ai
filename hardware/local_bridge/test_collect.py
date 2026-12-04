"""Synthetic parser and telemetry ingestion tests; no physical sensor claims."""
import json
from pathlib import Path
import tempfile
import unittest

from collect import decode, observations
from backend.app.telemetry.store import Stream, initialize, ingest, EvidenceTools

STAMP = "2026-12-04T00:00:00+00:00"


def packet(**updates):
    return (json.dumps(dict(schema=1, seq=0, uptime_ms=5000,
        temperature=27.5, humidity=70, illuminance=None) | updates) + "\n").encode()


class TestCollect(unittest.TestCase):
    def test_missing_and_provenance(self):
        stream = Stream("bench", "test", "synthetic_fixture", "synthetic", "test")
        obs = observations(decode(packet()), stream, STAMP)
        self.assertIsNone(obs[2].value)
        self.assertEqual(obs[2].quality, "missing")
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "test.sqlite"
            initialize(path)
            ingest(path, obs)
            tool = EvidenceTools(path, stream, STAMP)
            self.assertEqual(tool.latest("temperature", STAMP)["value"], 27.5)
            self.assertEqual(tool.latest("co2", STAMP)["status"], "missing")

    def test_reject_extra_pollutant(self):
        with self.assertRaises(ValueError):
            decode(packet(co2=800))

    def test_reject_invalid_counter(self):
        with self.assertRaises(ValueError):
            decode(packet(seq=True))

    def test_reject_bad_value(self):
        stream = Stream("bench", "test", "synthetic_fixture", "synthetic", "test")
        with self.assertRaises(ValueError):
            observations(decode(packet(humidity=101)), stream, STAMP)

    def test_reject_truncated(self):
        with self.assertRaises(ValueError):
            decode(packet()[:-1])


if __name__ == "__main__":
    unittest.main()
