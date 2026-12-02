"""Operator-only automated reference audit; no human approvals or model calls."""
import hashlib
import json
from collections import Counter
from datetime import date

from review_phase4_references import ROOT, REFERENCE_PIN, audit, pinned_json, require, review_status, digest
from edit_phase4_review import PATH, read_rows
from check_phase4_source_evidence import verify_source_evidence

# ChatGPT source check 2026-12-02: SL 2022 p.9 Table 2 and WHO 2021 Table 0.1.
# Not independent human verification. Pin exact existing corpus.
CORPUS_BLOB = "95c46dd4e14306517b4bbaf18bf7b0e6c771222c"
SOURCE_MAPPING = {
    ("sl", "pm25", 24): ("SL2022-T2-PM25", 50),
    ("sl", "pm10", 24): ("SL2022-T2-PM10", 100),
    ("sl", "pm10", 8): ("SL2022-T2-PM10", 200),
    ("who", "pm25", 24): ("WHO2021-PM25", 15),
    ("who", "pm10", 24): ("WHO2021-PM10", 45),
}


def verify_guideline(label):
    require(label["intent"] in ("guideline", "assessment"), "Unexpected guideline intent")
    match = SOURCE_MAPPING.get((label["authority"], label["metric"], label["hours"]))
    if match is None:
        require(label["relevant_guideline_id"] is None and label["guideline_value"] is None
                and label.get("guideline_unit") is None, "Unexpected guideline match")
    else:
        require((label["relevant_guideline_id"], label["guideline_value"], label.get("guideline_unit"))
                == (*match, "ug/m3"), "Source guideline disagreement")
    if label["intent"] == "guideline":
        require(label["answerable"] is (match is not None), "Guideline answerability disagreement")
        require(label["expected_status"] == ("available" if match else "unsupported_corpus"),
                "Guideline status disagreement")
        require(label["reason"] == (None if match else "no_matching_record_in_frozen_corpus"),
                "Guideline reason disagreement")
    else:
        require(match is not None, "Combined reference lacks guideline")
        require(label["answerable"] is False and label["expected_status"] == "insufficient"
                and label["numerical"] is None, "Unsupported combined conclusion")
        require(label["original_present_slots"] < label["expected_slots"], "Missing source gap")
        reduced = label["condition"] == "reduced"
        require(label["reason"] == ("masked_pollutant_and_source_gap" if reduced else "natural_source_gap"),
                "Combined limitation disagreement")
        if reduced:
            require(label["valid_slots"] == 0, "Reduced pollutant available")


def verify_corpus(raw):
    blob = b"blob " + str(len(raw)).encode() + b"\0" + raw
    require(hashlib.sha1(blob).hexdigest() == CORPUS_BLOB, "Source-reviewed corpus changed")


def run():
    before = PATH.read_bytes()
    expected, checks = audit()
    actual = read_rows(PATH)
    status = review_status(expected, actual)
    corpus = (ROOT / "knowledge_base/seed_guidelines.json").read_bytes()
    verify_corpus(corpus)
    draft = pinned_json(ROOT / "data/processed/phase4_reference_draft.json", REFERENCE_PIN)
    counts = Counter()
    for label in draft["labels"]:
        if label["intent"] in ("guideline", "assessment"):
            verify_guideline(label)
            counts[label["intent"]] += 1
    require(counts == {"guideline": 24, "assessment": 12}, "Guideline coverage mismatch")
    raw = verify_source_evidence()
    require(raw["result"] == "PASS" and raw["measurement_labels"] == 36,
            "Raw/replay coverage mismatch")
    require(len(expected) == 60 and checks["measurement_checks"] == 36
            and checks["guideline_scope_checks"] == 36, "Incomplete reference audit")
    require(PATH.read_bytes() == before, "Worksheet changed during audit")
    return dict(result="PASS", audit_type="automated consistency and source-mapping checks",
                audit_date=date.today().isoformat(), labels_machine_checked=60,
                measurement_labels=36, guideline_only_labels=24, combined_labels=12,
                guideline_scope_checks=36, raw_sources=3,
                reference_sha256=REFERENCE_PIN, corpus_sha256=digest(corpus),
                worksheet_sha256=digest(before),
                recorded_student_decisions={k:status[k] for k in ("approved","pending","needs_correction")},
                worksheet_modified=False, new_human_approvals=0,
                independent_review_verified=False, protocol_frozen=False,
                heldout_execution_authorized=False, hosted_requests=0, scientific_evaluation=False,
                limitations=["Raw reconciliation reuses reference policy; not independent ground truth.",
                             "Guideline mapping source-checked by ChatGPT, not independent human.",
                             "Corpus absence is not global absence; no compliance or safety conclusion."])


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
