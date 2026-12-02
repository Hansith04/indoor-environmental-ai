"""Phase 4A local reference audit and human review worksheet. No inference."""
import argparse
import csv
import hashlib
import json
import sys
from collections import Counter
from dataclasses import asdict
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from backend.app.ai.phase4_comparison import CONDITIONS, PREPARATION_PIN, registry
from backend.app.ai.phase4_binding import RUN, bind_evaluation, unique_object, validate_case_request
from backend.app.ai.phase3a import telemetry, guideline_id

REFERENCE_PIN = "d0481c654aff810a247a7d188a6d1c2802b9e1b352977870e4bed79d4be667b0"
FIXED_FIELDS = ("question_id", "condition", "category", "case_id", "request",
                "start_utc", "end_utc", "answerable", "expected_status",
                "reference_details", "source_to_check", "label_sha256")
REVIEW_FIELDS = ("decision", "reviewer", "review_date", "review_notes")
FIELDS = FIXED_FIELDS + REVIEW_FIELDS


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def pinned_json(path, expected):
    raw = path.read_bytes()
    require(digest(raw) == expected, "Pinned artifact digest mismatch")
    return json.loads(raw, object_pairs_hook=unique_object)


def close_number(actual, expected):
    a, b = Decimal(str(actual)), Decimal(str(expected))
    return a.is_finite() and b.is_finite() and abs(a-b) <= max(Decimal("1e-9"), abs(b)*Decimal("1e-12"))


def compare_evidence(label, evidence):
    require(evidence["status"] == label["expected_status"], "Reference status disagreement")
    require(evidence["metric"] == label["metric"], "Reference metric disagreement")
    if label["intent"] != "latest":
        require(evidence["expected_count"] == label["expected_slots"]
                and evidence["valid_count"] == label["valid_slots"], "Reference count disagreement")
    if "age_seconds" in label:
        require(evidence["age_seconds"] == label["age_seconds"], "Reference freshness disagreement")
    n = label["numerical"]
    if n is None:
        require(all(evidence.get(k) is None for k in ("value","mean","min","max")),
                "Unavailable numeric reference leaked value")
        return
    require(evidence["unit"] == n["unit"], "Reference unit disagreement")
    keys = ("value",) if label["intent"] == "latest" else ("mean","min","max")
    require(all(close_number(evidence[k],n[k]) for k in keys), "Reference arithmetic disagreement")
    if label["intent"] == "latest":
        require(datetime.fromisoformat(evidence["observation"]["observed_at"]) ==
                datetime.fromisoformat(n["observed_at"]), "Reference timestamp disagreement")
    else:
        require(evidence["valid_count"] == n["count"], "Reference summary count disagreement")


def worksheet_row(label, corpus):
    details = {k:label[k] for k in ("reason","numerical","relevant_guideline_id","guideline_value",
               "guideline_unit","age_seconds","expected_slots","valid_slots","original_present_slots")
               if k in label and label[k] is not None}
    source = []
    if label["intent"] != "guideline":
        source.append("Original CSV: "+label["case_id"].split("--")[0]+".csv; use stated interval and mask")
    g=label["relevant_guideline_id"]
    if g is not None:
        require(g in corpus,"Missing guideline source")
        source.append(corpus[g]["url"]+" | "+corpus[g]["locator"])
    elif label["intent"] == "guideline":
        source.append("Check all four records in knowledge_base/seed_guidelines.json; corpus scope only")
    return dict(question_id=label["question_id"],condition=label["condition"],category=label["category"],
                case_id=label["case_id"],
                request=json.dumps({k:label[k] for k in ("intent","metric","hours","authority")},sort_keys=True),
                start_utc=label["reference_start"],end_utc=label["reference_end"],
                answerable=str(label["answerable"]).lower(),expected_status=label["expected_status"],
                reference_details=json.dumps(details,sort_keys=True),source_to_check="; ".join(source),
                label_sha256=digest(json.dumps(label,sort_keys=True,separators=(",",":")).encode()),
                decision="pending",reviewer="",review_date="",review_notes="")


def audit():
    draft=pinned_json(ROOT/"data"/"processed"/"phase4_reference_draft.json",REFERENCE_PIN)
    require(draft["preparation_pin"]==PREPARATION_PIN,"Reference preparation pin mismatch")
    root=ROOT/"data"/"replay"/RUN
    pins=pinned_json(root/"preparation_pins.json",PREPARATION_PIN)
    corpus={r["id"]:r for r in json.loads((ROOT/"knowledge_base"/"seed_guidelines.json").read_text())}
    require(len(corpus)==4,"Unexpected guideline corpus size")
    questions={q.id:q for q in registry()}
    expected={(q,c) for q in questions for c in CONDITIONS}
    labels=draft["labels"]
    require(len(labels)==60 and {(r["question_id"],r["condition"]) for r in labels}==expected,
            "Reference coverage mismatch")
    bindings={}
    rows=[]
    count=Counter()
    for label in labels:
        q=questions[label["question_id"]]
        c=label["condition"]
        require(label["case_id"]==q.case_id and label["category"]==q.category
                and all(label[k]==v for k,v in asdict(q.request).items())
                and label["review_status"]=="pending" and type(label["answerable"]) is bool,
                "Reference request mismatch")
        key=(c,q.case_id)
        if key not in bindings:
            bindings[key]=bind_evaluation(root,c,q.case_id,pins["manifest_sha256"][c][q.case_id])
        b=bindings[key]
        validate_case_request(b,q.request)
        require(datetime.fromisoformat(label["reference_start"])==datetime.fromisoformat(b.start)
                and datetime.fromisoformat(label["reference_end"])==datetime.fromisoformat(b.end),
                "Reference interval mismatch")
        if q.request.intent in ("guideline","assessment"):
            require(guideline_id(q.request)==label["relevant_guideline_id"],"Guideline scope disagreement")
            count["guideline_scope_checks"]+=1
        if q.request.intent!="guideline":
            evidence=telemetry(b,q.request,"latest" if q.request.intent=="latest" else "window")
            compare_evidence(label,evidence)
            count["measurement_checks"]+=1
        else:
            require(label["answerable"]==(label["relevant_guideline_id"] is not None),
                    "Guideline answerability disagreement")
        rows.append(worksheet_row(label,corpus))
    require(len(bindings)==36,"Binding coverage mismatch")
    return rows,count


def review_status(expected, actual):
    require(len(actual)==len(expected),"Review row count mismatch")
    bykey={(r["question_id"],r["condition"]):r for r in actual}
    require(len(bykey)==len(expected),"Duplicate review rows")
    counts=Counter()
    for original in expected:
        key=(original["question_id"],original["condition"])
        require(key in bykey,"Missing review row")
        row=bykey[key]
        require(all(row[k]==original[k] for k in FIXED_FIELDS),"Reference worksheet changed")
        d=row["decision"]
        require(d in ("pending","approved","needs_correction"),"Invalid review decision")
        if d!="pending":
            require(bool(row["reviewer"].strip()) and bool(row["review_notes"].strip()),
                    "Reviewer and evidence-check notes required")
            day=date.fromisoformat(row["review_date"])
            require(day<=date.today(),"Future review date")
        counts[d]+=1
    return counts


def main():
    p=argparse.ArgumentParser(description=__doc__)
    g=p.add_mutually_exclusive_group(required=True)
    g.add_argument("--prepare",action="store_true")
    g.add_argument("--check-review",action="store_true")
    args=p.parse_args()
    rows,count=audit()
    path=ROOT/"data"/"processed"/"phase4_reference_review.csv"
    if args.prepare:
        with path.open("x",encoding="utf-8",newline="") as f:
            writer=csv.DictWriter(f,fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(rows)
    with path.open(encoding="utf-8-sig",newline="") as f:
        reader=csv.DictReader(f,strict=True)
        require(tuple(reader.fieldnames)==FIELDS,"Unexpected review columns")
        actual=list(reader)
    status=review_status(rows,actual)
    print(json.dumps(dict(result="PASS",labels=len(rows),bindings=36,checks=count,
                          review_counts={k:status[k] for k in ("pending","approved","needs_correction")},
                          review_complete=status["approved"]==len(rows),
                          review_sha256=digest(path.read_bytes()),
                          hosted_requests=0,scientific_evaluation=False),indent=2))


if __name__=="__main__":
    main()
