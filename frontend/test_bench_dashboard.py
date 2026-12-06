import sqlite3
from contextlib import closing
import tempfile
import unittest
from pathlib import Path
from bench_dashboard import read_capture, render

class TestDashboard(unittest.TestCase):
    def test_snapshot(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "bench.sqlite"
            with closing(sqlite3.connect(path)) as db, db:
                db.execute("CREATE TABLE observations (room,device,source,kind,run,metric,unit,observed_at,value,quality)")
                db.execute("INSERT INTO observations VALUES (?,?,?,?,?,?,?,?,?,?)", ("<bench>","device","usb_serial_host_receipt","live","fixture","temperature","degC","2026-12-06T00:00:00+00:00",30.1,"valid"))
            stream, grouped = read_capture(path)
            page = render(stream, grouped)
            self.assertIn("30.10 °C", page)
            self.assertIn("&lt;bench&gt;", page)
            self.assertIn("Unavailable", page)
            self.assertIn("not a live feed", page)
            self.assertIn("not measured", page)

    def test_reject_replay(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "replay.sqlite"
            with closing(sqlite3.connect(path)) as db, db:
                db.execute("CREATE TABLE observations (room,device,source,kind,run,metric,unit,observed_at,value,quality)")
                db.execute("INSERT INTO observations VALUES (?,?,?,?,?,?,?,?,?,?)", ("bench","device","historical","replay","fixture","temperature","degC","2026-12-06T00:00:00+00:00",30.1,"valid"))
            with self.assertRaises(ValueError):
                read_capture(path)

if __name__ == "__main__":
    unittest.main()
