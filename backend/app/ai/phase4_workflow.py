"""Offline operator scoring queue and aggregation; no model or network calls."""
import argparse
import json
from pathlib import Path

from backend.app.ai.phase4_scoring import evaluate, index_unique, key, numerical_match, require


def structured_judgment(label, output):
    """Only narrowly check C's actual canonical output or application abstention.
    A/B free prose (including abstentions) requires an explicit scorer judgment.
    Uncertain/malformed cases return None rather than inventing a score.
    """
    if output["system"] != "C" or output["execution_status"] != "completed":
        return None
    try:
        from backend.app.ai.phase3b import permitted_answer
        intent = label["intent"]
        evidence = output["evidence"]
        cited = output["cited_evidence_ids"]
        available = output["available_evidence_ids"]
        base = dict(question_id=label["question_id"], condition=label["condition"],
                    system="C", reviewer="phase4-structured-v1",
                    review_kind="automated_structured", supported_citation_ids=[],
                    factual_correct=True, grounded=False, unsupported_claim=False,
                    limitation_correct=False)
        if output["abstained"] is True:
            if (label["answerable"] or output["answer"] is not None
                    or output["model_text"] is not None or cited):
                return None
            status = label["expected_status"]
            reasons = set(output["reasons"])
            if intent == "guideline":
                valid = (status == "unsupported_corpus"
                         and label["relevant_guideline_id"] is None
                         and reasons == {"no_matching_guideline_evidence"}
                         and not evidence.get("guidelines"))
            else:
                tool = "latest" if intent == "latest" else "window"
                e = evidence[tool]
                valid = (e["status"] == status and status in
                         ("missing", "stale", "suspect", "insufficient")
                         and status in reasons
                         and all(e.get(k) is None for k in ("value", "mean", "min", "max")))
                allowed = {status}
                if intent == "assessment":
                    allowed |= {"regulatory_or_safety_assessment_not_validated",
                                "no_matching_guideline_evidence"}
                    valid = valid and "regulatory_or_safety_assessment_not_validated" in reasons
                valid = valid and reasons <= allowed
            if valid:
                return base | dict(limitation_correct=True,
                    notes="Actual application abstention and status match reference; no generated claims.")
            return None
        if (output["abstained"] is not False or not label["answerable"]
                or intent not in ("latest", "window")
                or output["answer"] != output["model_text"]
                or output["answer"] != permitted_answer(output)
                or not cited or len(cited) != len(set(cited))
                or set(cited) != set(available)
                or not all(i.startswith("telemetry:") for i in cited)):
            return None
        e, n = evidence[intent], label["numerical"]
        if e["status"] != "available" or e["metric"] != label["metric"] or e["unit"] != n["unit"]:
            return None
        if e["stream"]["kind"] != "replay":
            return None
        if intent == "latest":
            valid = (numerical_match(e["value"], n["value"])
                     and e["observation"]["observed_at"] == n["observed_at"])
        else:
            valid = (e["start"] == label["reference_start"]
                     and e["end"] == label["reference_end"]
                     and e["valid_count"] == n["count"]
                     and all(numerical_match(e[k], n[k]) for k in ("mean", "min", "max")))
        if valid:
            return base | dict(grounded=True, supported_citation_ids=list(cited),
                notes="Actual canonical response matches supplied evidence and independent decimal reference within rubric tolerance.")
    except (KeyError, TypeError, ValueError, AttributeError):
        pass
    return None


def workflow(schedule, labels, outputs, judgments=(), *, allow_structured=True):
    planned = [tuple(k) for k in schedule]
    require(len(set(planned)) == len(planned), "Duplicate schedule")
    refs = index_unique(labels, lambda r: (r["question_id"], r["condition"]))
    actual = index_unique(outputs, key)
    reviews = index_unique(judgments, key)
    require(set(refs) == {k[:2] for k in planned}, "Reference coverage mismatch")
    require(set(reviews) <= set(actual) <= set(planned), "Unexpected run or judgment")
    if not allow_structured:
        require(all(j.get("review_kind") in ("human", "ai_assisted") for j in reviews.values()),
                "Primary scoring requires explicit human or AI-assisted judgments")
    from backend.app.ai.phase4_scoring import score_run
    pending, automatic = [], 0
    for identity in planned:
        out = actual.get(identity)
        label = refs[identity[:2]]
        if out is not None and out["execution_status"] == "completed" and identity not in reviews:
            j = structured_judgment(label, out) if allow_structured else None
            if j is None:
                pending.append(identity)
                continue
            reviews[identity] = j
            automatic += 1
        score_run(identity, label, out, reviews.get(identity))
    # Do not publish partial metrics as final scores or classify unjudged output as failure.
    report = None if pending else evaluate(planned, labels, outputs, list(reviews.values()))
    return dict(pending=[list(k) for k in pending], automatic_judgments=automatic,
                judgments=list(reviews.values()), report=report,
                scientific_evaluation=False, hosted_requests=0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bundle", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    data = json.loads(args.bundle.read_text(encoding="utf-8"))
    require(data.get("execution_environment") == "mock_http_only"
            and data.get("scientific_evaluation") is False, "Only mock bundles authorized")
    result = workflow(data["schedule"], data["labels"], data["outputs"], data.get("judgments", []))
    with args.output.open("x", encoding="utf-8") as f:
        json.dump(result, f, indent=2, allow_nan=False)
        f.write("\n")
    print(json.dumps(dict(pending=len(result["pending"]), automatic=result["automatic_judgments"],
                          report_ready=result["report"] is not None, hosted_requests=0,
                          scientific_evaluation=False)))


if __name__ == "__main__":
    main()
