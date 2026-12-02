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


def pending_pairs(rows, question=None):
    """Group by question, retain both conditions, never select completed pairs."""
    groups = {}
    for row in rows:
        groups.setdefault(row["question_id"], []).append(row)
    pairs = []
    for qid, group in groups.items():
        require(len(group) == 2 and {r["condition"] for r in group} == {"full", "reduced"},
                "Expected exactly one full and one reduced row per question")
        if (question is None or qid == question) and any(r["decision"] == "pending" for r in group):
            pairs.append(sorted(group, key=lambda r: r["condition"] != "full"))
    return pairs


def ask_decision(row, reviewer, *, allow_reset=False):
    """Return an explicit change, None for skip, or 'quit'; never infer approval."""
    print("1 Approve after actual checks | 2 Needs correction | 3 Skip | "
          + ("4 Return to pending | " if allow_reset else "") + "q Quit")
    choice = input(f"{row['condition']} decision: ").strip().lower()
    if choice == "q":
        return "quit"
    if choice == "1":
        answer = input("Have you personally completed all applicable checks for THIS condition? (yes/no/q): ").strip().lower()
        if answer == "q":
            return "quit"
        if answer != "yes":
            print("Unchanged; no approval recorded.")
            return None
    elif choice == "4" and allow_reset:
        answer = input("Clear current review decision and notes? (yes/no/q): ").strip().lower()
        if answer == "q":
            return "quit"
        if answer == "yes":
            return dict(decision="pending", reviewer="", review_date="", review_notes="")
        return None
    elif choice != "2":
        return None
    notes = input("Describe actual evidence checks or discrepancy (q to quit): ").strip()
    if notes.lower() == "q":
        return "quit"
    if not notes:
        print("Notes required; unchanged.")
        return None
    return dict(decision="approved" if choice == "1" else "needs_correction",
                reviewer=reviewer, review_date=date.today().isoformat(), review_notes=notes)


def review_session(rows, expected, previous, groups, reviewer, paired=False):
    """Display paired evidence locally, save each explicit decision separately."""
    for i, group in enumerate(groups, 1):
        counts = review_status(expected, rows)
        print(f"\nSession {'pair' if paired else 'row'} {i}/{len(groups)} | "
              f"Recorded approvals {counts['approved']}/{len(rows)}")
        if paired:
            print("Inspect shared original source/guideline once; compare BOTH conditions.")
            print("Check availability, mask, freshness, window and reason separately as applicable.")
            for row in group:
                show(row)
            print("Existing non-pending decisions are read-only in paired mode.")
        for row in group:
            if paired and row["decision"] != "pending":
                continue
            if not paired:
                show(row)
            try:
                change = ask_decision(row, reviewer, allow_reset=not paired)
            except (EOFError, KeyboardInterrupt):
                print("\nReview ended; previously saved decisions retained.")
                return
            if change == "quit":
                return
            if change is None:
                continue
            row.update(change)
            save_review(PATH, expected, rows, previous)
            previous = PATH.read_bytes()
            print("Saved one decision. You may quit at any time.")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--question", help="Review a specified question; paired mode selects only pending rows")
    p.add_argument("--paired", action="store_true", help="Show full/reduced together; preserve non-pending decisions")
    p.add_argument("--limit", type=int, default=10, help="Maximum pairs in paired mode, otherwise rows")
    args = p.parse_args()
    require(args.limit > 0, "Limit must be positive")
    expected, _ = audit()
    previous = PATH.read_bytes()
    rows = read_rows(PATH)
    require(PATH.read_bytes() == previous, "Worksheet changed; restart review")
    review_status(expected, rows)
    if args.paired:
        groups = pending_pairs(rows, args.question)[:args.limit]
    else:
        groups = [[r] for r in rows if
                  (r["question_id"] == args.question if args.question else r["decision"] == "pending")][:args.limit]
    if not groups:
        print("No matching rows.")
        return
    reviewer = input("Actual reviewer name: ").strip()
    require(bool(reviewer), "Reviewer name required")
    review_session(rows, expected, previous, groups, reviewer, paired=args.paired)
    counts = review_status(expected, rows)
    print(json.dumps({k: counts[k] for k in ("pending", "approved", "needs_correction")}, indent=2))
    print("Run scripts/review_phase4_references.py --check-review for the audit summary.")


if __name__ == "__main__":
    main()
