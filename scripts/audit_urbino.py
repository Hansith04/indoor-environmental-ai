"""Inspect original Urbino CSV bytes without inferring units, timezone or sensor identity."""
import csv
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = {
    "olivetti.csv": "366389da2b579596a236e5c76a3a31ea",
    "turing.csv": "f4f6d3f670f9713a77b23ecf17f7750b",
    "von_neumann.csv": "28774d3b79182e7a425f67fd136bda1a",
}
MISSING = {"", "na", "n/a", "nan", "null", "none"}


def audit(path, expected_md5):
    raw = path.read_bytes()
    md5 = hashlib.md5(raw, usedforsecurity=False).hexdigest()
    if md5 != expected_md5:
        raise ValueError(f"Publisher checksum mismatch: {path.name}; stop")
    with path.open(encoding="utf-8-sig", newline="") as handle:
        sample = handle.read(8192)
        dialect = csv.Sniffer().sniff(sample, delimiters=",;\t")
        handle.seek(0)
        reader = csv.reader(handle, dialect, strict=True)
        headers = next(reader)
        if not headers or any(not h.strip() for h in headers) or len(set(headers)) != len(headers):
            raise ValueError(f"Empty or duplicate column name: {path.name}")
        stats = {h: {"missing_token_count": 0, "finite_numeric_count": 0,
                     "other_count": 0, "min_numeric": None, "max_numeric": None}
                 for h in headers}
        count = malformed = 0
        first = last = None
        for row in reader:
            count += 1
            if len(row) != len(headers):
                malformed += 1
                continue
            if first is None:
                first = row
            last = row
            for h, cell in zip(headers, row):
                s = stats[h]
                cell = cell.strip()
                if cell.casefold() in MISSING:
                    s["missing_token_count"] += 1
                    continue
                try:
                    n = float(cell)
                except ValueError:
                    s["other_count"] += 1
                    continue
                if not math.isfinite(n):
                    s["other_count"] += 1
                    continue
                s["finite_numeric_count"] += 1
                s["min_numeric"] = n if s["min_numeric"] is None else min(n, s["min_numeric"])
                s["max_numeric"] = n if s["max_numeric"] is None else max(n, s["max_numeric"])
    return {"file": path.name, "publisher_md5_verified": True,
            "sha256": hashlib.sha256(raw).hexdigest(), "delimiter": dialect.delimiter,
            "rows": count, "malformed_rows": malformed, "columns": headers,
            "column_profiles": stats, "first_record": first, "last_record": last,
            "limitations": "Preliminary audit only: no units, timezone, cadence, duplicate or physical-quality inference. Missing tokens are lexical candidates, not a validated missingness policy."}


def main():
    folder = ROOT / "data" / "raw" / "urbino"
    results = [audit(folder / name, digest) for name, digest in EXPECTED.items()]
    print(json.dumps({"dataset_doi": "10.5281/zenodo.17487080",
                      "provenance": "public historical dataset; not local live measurements",
                      "files": results}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
