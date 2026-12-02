"""Local human-only review interface. Never sends reference data to a provider."""
import argparse
import csv
import json
import os
import tempfile
from datetime import date
from pathlib import Path

from review_phase4_references import ROOT, FIELDS, audit, review_status, require

PATH = ROOT / "data" / "processed" / "phase4_reference_review.csv"


def read_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f, strict=True)
        require(tuple(reader.fieldnames) == FIELDS, "Unexpected worksheet columns")
        return list(reader)


def save_review(path, expected, rows, previous):
    """Validate before replacing; reject a worksheet changed since reading."""
    review_status(expected, rows)
    require(path.read_bytes() == previous, "Worksheet changed; restart review")
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix="review-backup-",
                                     suffix=".csv", delete=False) as backup:
        backup.write(previous)
    temp = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", newline="",
                                         dir=path.parent, suffix=".tmp",
                                         delete=False) as f:
            temp = f.name
            writer = csv.DictWriter(f, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(rows)
        require(read_rows(Path(temp)) == rows, "Round-trip mismatch")
        require(path.read_bytes() == previous, "Worksheet changed; restart review")
        os.replace(temp, path)
        temp = None
    finally:
        if temp is not None:
            os.unlink(temp)


def show(row):
    print("\n" + "=" * 65)
    print(row["question_id"], "|", row["condition"], "|", row["category"])
    print("Current decision:", row["decision"])
    if row["review_notes"]:
        print("Previous notes:", row["review_notes"])
    req = json.loads(row["request"])
    print("Request:", json.dumps(req, indent=2))
    print("Interval:", row["start_utc"], "to", row["end_utc"], "UTC")
    print("Answerable:", row["answerable"], "| Expected status:", row["expected_status"])
    print("Reference:", json.dumps(json.loads(row["reference_details"]), indent=2))
    print("Source:", row["source_to_check"])
    if req["intent"] != "guideline":
        print("CHECK: original source, interval/timestamps, units, counts/values or gaps,")
        print("       freshness where relevant, and full/reduced availability or mask.")
    if req["intent"] in ("guideline", "assessment"):
        print("CHECK: official source and locator or absence within the four-record corpus,")
        print("       authority, metric, period, value/unit, and applicability limits.")
    print("For combined assessments also check averaging sufficiency and abstention reason.")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--question", help="Review a specified question, including prior decisions")
    p.add_argument("--limit", type=int, default=10, help="Maximum rows shown per session")
    args = p.parse_args()
    require(args.limit > 0, "Limit must be positive")
    expected, _ = audit()
    previous = PATH.read_bytes()
    rows = read_rows(PATH)
    require(PATH.read_bytes() == previous, "Worksheet changed; restart review")
    review_status(expected, rows)
    selected = [r for r in rows if
                (r["question_id"] == args.question if args.question else r["decision"] == "pending")]
    if not selected:
        print("No matching rows.")
        return
    reviewer = input("Actual reviewer name: ").strip()
    require(bool(reviewer), "Reviewer name required")
    for i, row in enumerate(selected[:args.limit], 1):
        counts = review_status(expected, rows)
        print(f"\nSession row {i}/{min(len(selected), args.limit)} | "
              f"Recorded approvals {counts['approved']}/{len(rows)}")
        show(row)
        print("1 Approve after actual checks | 2 Needs correction | 3 Skip | 4 Return to pending | q Quit")
        choice = input("Decision: ").strip().lower()
        if choice == "q":
            break
        if choice not in ("1", "2", "4"):
            continue
        if choice == "1" and input("Have you personally completed all applicable checks? (yes/no): ").strip().lower() != "yes":
            print("Unchanged; no approval recorded.")
            continue
        if choice == "4":
            if input("Clear current review decision and notes? (yes/no): ").strip().lower() != "yes":
                continue
            row.update(decision="pending", reviewer="", review_date="", review_notes="")
        else:
            notes = input("Describe actual evidence checks or discrepancy: ").strip()
            if not notes:
                print("Notes required; unchanged.")
                continue
            row.update(decision="approved" if choice == "1" else "needs_correction",
                       reviewer=reviewer, review_date=date.today().isoformat(), review_notes=notes)
        save_review(PATH, expected, rows, previous)
        previous = PATH.read_bytes()
        print("Saved one decision. You may quit at any time.")
    counts = review_status(expected, rows)
    print(json.dumps({k: counts[k] for k in ("pending", "approved", "needs_correction")}, indent=2))
    print("Run scripts/review_phase4_references.py --check-review for the audit summary.")


if __name__ == "__main__":
    main()
