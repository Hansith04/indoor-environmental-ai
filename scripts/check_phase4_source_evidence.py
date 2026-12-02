"""Operator-only read-only raw/replay reconciliation; no model calls or approvals."""
import json
import sqlite3
from contextlib import closing
from datetime import datetime, timedelta
from collections import Counter

from review_phase4_references import audit, pinned_json, REFERENCE_PIN, ROOT, require
from prepare_phase4_references import read_source, valid, reference, UNITS
from backend.app.ai.phase4_comparison import registry
from backend.app.ai.phase4_binding import RUN, FULL, REDUCED


def verify_rows(records, source, metrics):
    """Compare each stored observation to the corresponding raw value and screen."""
    expected = {(t, m) for t in source for m in metrics}
    seen = set()
    for metric, timestamp, value, unit, quality in records:
        key = (datetime.fromisoformat(timestamp), metric)
        require(key in expected and key not in seen, "Unexpected replay observation")
        seen.add(key)
        raw = source[key[0]]
        require(value == float(raw[metric]), "Raw/replay value mismatch")
        require(unit == UNITS[metric], "Stored unit mismatch")
        require(quality == ("valid" if valid(raw, metric) else "suspect"), "Quality mismatch")
    require(seen == expected, "Raw/replay coverage or mask mismatch")


def verify_source_evidence(*, verbose=False):
    audit()
    draft = pinned_json(ROOT / "data/processed/phase4_reference_draft.json", REFERENCE_PIN)
    questions = {q.id: q for q in registry()}
    labels = [r for r in draft["labels"] if r["intent"] != "guideline"]
    require(len(labels) == 36, "Unexpected measurement reference count")
    counts = Counter()
    for room in ("olivetti", "turing", "von_neumann"):
        raw = read_source(room)
        for label in labels:
            if not label["case_id"].startswith(room + "--"):
                continue
            q = questions[label["question_id"]]
            condition = label["condition"]
            start = datetime.fromisoformat(label["reference_start"])
            end = datetime.fromisoformat(label["reference_end"])
            require(end - start == timedelta(hours=q.request.hours), "Interval duration mismatch")
            present = {t: v for t, v in raw.items() if start < t <= end}
            require(all((t - start) % timedelta(minutes=5) == timedelta(0) for t in present),
                    "Raw interval grid mismatch")
            metrics = FULL if condition == "full" else REDUCED
            db = ROOT / "data/replay" / RUN / condition / label["case_id"] / "observations.sqlite"
            with closing(sqlite3.connect(db.resolve().as_uri() + "?mode=ro", uri=True)) as conn:
                conn.execute("PRAGMA query_only=ON")
                records = conn.execute("SELECT metric, observed_at, value, unit, quality FROM observations").fetchall()
            verify_rows(records, present, metrics)
            # Recompute with the existing reference policy; not a second independent algorithm.
            require(reference(q, condition, start, end, raw) == label,
                    "Reference recomputation mismatch")
            counts[condition] += 1
            counts["combined" if label["intent"] == "assessment" else "other_measurement"] += 1
            if verbose:
                print(label["question_id"], condition, "PASS (local consistency)")
    require(counts["full"] == counts["reduced"] == 18, "Condition coverage mismatch")
    return dict(result="PASS", raw_sources=3, measurement_labels=36,
                          full=counts["full"], reduced=counts["reduced"],
                          combined=counts["combined"], other_measurement=counts["other_measurement"],
                          guideline_only_labels_not_reviewed=24, worksheet_modified=False,
                          hosted_requests=0, scientific_evaluation=False,
                          human_approval=False)


def main():
    print(json.dumps(verify_source_evidence(verbose=True), indent=2))


if __name__ == "__main__":
    main()
