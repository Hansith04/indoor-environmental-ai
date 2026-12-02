"""Operator/scorer-only pilot aggregation. No inference, file access or LLM judging.

Judgments are supplied by an actual scorer; this module never infers prose
correctness from citation membership or uses application evidence as model output.
"""
from collections import Counter
from decimal import Decimal, InvalidOperation
from math import isfinite
from statistics import mean

SYSTEMS = ("A", "B", "C")
CONDITIONS = ("full", "reduced")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def numerical_match(actual, reference):
    try:
        a, b = Decimal(str(actual)), Decimal(str(reference))
        return a.is_finite() and b.is_finite() and abs(a-b) <= max(Decimal("0.01"), abs(b)*Decimal("0.000001"))
    except (InvalidOperation, ValueError):
        return False


def ratio(n, d):
    return {"numerator": n, "denominator": d, "rate": n/d if d else None}


def index_unique(items, key):
    result = {}
    for item in items:
        k = key(item)
        require(k not in result, "Duplicate record identity")
        result[k] = item
    return result


def key(row):
    return row["question_id"], row["condition"], row["system"]


def score_run(identity, label, output=None, judgment=None):
    q, condition, system = identity
    require((label["question_id"], label["condition"]) == (q, condition)
            and type(label["answerable"]) is bool, "Reference identity or answerability mismatch")
    row = dict(question_id=q, condition=condition, system=system, category=label["category"],
               answerable=label["answerable"], execution_status="unrun", supported=False,
               appropriate_abstention=False, factual_correct=None, grounded=None,
               unsupported_claim=None, unknown_citation=False, citation_supported=0, citation_total=0,
               retrieval_relevant=system != "A" and label.get("relevant_guideline_id") is not None,
               retrieval_attempted=False, retrieval_hit=False, accepted_hit=None,
               seconds=None, provider_attempts=None)
    if output is None:
        require(judgment is None, "Judgment without execution")
        return row
    require(key(output)==identity and output["category"]==label["category"], "Output identity mismatch")
    status = output["execution_status"]
    require(status in ("completed", "failed"), "Unknown execution status")
    latency = output["end_to_end_seconds"]
    calls = output["provider_attempts"]
    require(type(latency) in (int,float) and isfinite(latency) and latency>=0
            and type(calls) is int and calls>=0, "Invalid execution measurements")
    attempted = output["retrieval_attempted"]
    ranked = output["retrieved_ids"]
    require(type(attempted) is bool and isinstance(ranked,list) and all(type(x) is str for x in ranked)
            and len(ranked)<=2 and (attempted or not ranked), "Invalid retrieval trace")
    relevant = label.get("relevant_guideline_id")
    row.update(execution_status=status, seconds=latency, provider_attempts=calls,
               retrieval_attempted=attempted, retrieval_hit=row["retrieval_relevant"] and relevant in ranked)
    if system=="C" and row["retrieval_relevant"]:
        row["accepted_hit"] = relevant in output["accepted_guideline_ids"]
    if status=="failed":
        require(judgment is None and output["abstained"] is None, "Failure cannot be scored as abstention")
        return row
    require(type(output["abstained"]) is bool, "Invalid abstention flag")
    require(judgment is not None and key(judgment)==identity, "Completed run requires matching scoring judgment")
    require(judgment.get("reviewer","").strip() and judgment.get("notes","").strip()
            and judgment.get("review_kind") in ("human","ai_assisted","automated_structured"),
            "Scorer provenance and notes required")
    for field in ("factual_correct","grounded","unsupported_claim","limitation_correct"):
        require(type(judgment.get(field)) is bool, "Missing binary judgment: "+field)
    cited = output["cited_evidence_ids"]
    available = output["available_evidence_ids"]
    require(isinstance(cited,list) and isinstance(available,list)
            and all(type(x) is str for x in cited+available), "Malformed citation trace")
    supported = judgment["supported_citation_ids"]
    require(isinstance(supported,list) and all(type(x) is str for x in supported)
            and len(set(supported))==len(supported) and set(supported)<=set(cited)&set(available),
            "Supporting citation IDs not supplied and cited")
    unknown = set(cited)-set(available)
    grounded = judgment["grounded"]
    if grounded and not output["abstained"]:
        require(not unknown and not judgment["unsupported_claim"], "Grounding contradicts unsupported evidence")
        if label["intent"]=="guideline":
            require(relevant is not None and relevant in supported, "Missing relevant guideline citation")
        elif label["intent"] in ("latest","window"):
            needed = {x for x in available if x.startswith("telemetry:")}
            require(bool(needed) and needed<=set(supported), "Incomplete telemetry citations")
    # Duplicate IDs cannot inflate precision; count unique cited IDs.
    row.update(factual_correct=judgment["factual_correct"], grounded=grounded,
               unsupported_claim=judgment["unsupported_claim"], unknown_citation=bool(unknown),
               citation_supported=len(supported), citation_total=len(set(cited)),
               review_kind=judgment["review_kind"])
    row["supported"] = (row["answerable"] and not output["abstained"] and row["factual_correct"]
                        and grounded and not row["unsupported_claim"] and not row["unknown_citation"])
    row["appropriate_abstention"] = (not row["answerable"] and output["abstained"]
                                     and judgment["limitation_correct"] and not row["unsupported_claim"] and not row["unknown_citation"])
    return row


def summarize(rows):
    completed = [r for r in rows if r["execution_status"]=="completed"]
    attempted = [r for r in rows if r["execution_status"]!="unrun"]
    answerable = [r for r in rows if r["answerable"]]
    unanswerable = [r for r in rows if not r["answerable"]]
    relevant = [r for r in rows if r["retrieval_relevant"]]
    retrieval = [r for r in relevant if r["retrieval_attempted"]]
    return dict(planned=len(rows), execution_counts={s:sum(r["execution_status"]==s for r in rows)
                    for s in ("completed","failed","unrun")},
                supported_coverage=ratio(sum(r["supported"] for r in rows),len(answerable)),
                appropriate_abstention=ratio(sum(r["appropriate_abstention"] for r in rows),len(unanswerable)),
                supported_coverage_completed=ratio(sum(r["supported"] for r in completed),sum(r["answerable"] for r in completed)),
                abstention_completed=ratio(sum(r["appropriate_abstention"] for r in completed),sum(not r["answerable"] for r in completed)),
                factual_correctness_completed=ratio(sum(r["factual_correct"] for r in completed),len(completed)),
                unsupported_claims_completed=ratio(sum(r["unsupported_claim"] for r in completed),len(completed)),
                unsupported_claims_planned=ratio(sum(r["unsupported_claim"] for r in completed),len(rows)),
                unknown_citation_rate=ratio(sum(r["unknown_citation"] for r in completed),len(completed)),
                citation_precision=ratio(sum(r["citation_supported"] for r in completed),sum(r["citation_total"] for r in completed)),
                citation_coverage=ratio(sum(r["citation_total"]>0 for r in completed),len(completed)),
                recall_at_2_planned=ratio(sum(r["retrieval_hit"] for r in relevant),len(relevant)),
                recall_at_2_attempted=ratio(sum(r["retrieval_hit"] for r in retrieval),len(retrieval)),
                retrieval_attempt_coverage=ratio(len(retrieval),len(relevant)),
                accepted_guideline_coverage=ratio(sum(r["accepted_hit"] is True for r in relevant),
                    sum(r["accepted_hit"] is not None for r in relevant)),
                mean_attempted_seconds=mean(r["seconds"] for r in attempted) if attempted else None,
                provider_attempts=sum(r["provider_attempts"] for r in attempted),
                scorer_kinds=dict(Counter(r["review_kind"] for r in completed)))


def paired(rows, field, dimension, first, second, eligibility):
    other = "condition" if dimension=="system" else "system"
    groups = {}
    for r in rows:
        if r[dimension] in (first,second) and eligibility(r):
            groups.setdefault((r["question_id"],r[other]),{})[r[dimension]]=r
    pairs = [g for g in groups.values() if set(g)=={first,second}]
    deltas = [int(g[second][field])-int(g[first][field]) for g in pairs]
    return dict(pairs=len(pairs), improved=sum(d==1 for d in deltas),
                worsened=sum(d==-1 for d in deltas), unchanged=sum(d==0 for d in deltas),
                mean_difference=mean(deltas) if deltas else None)


def evaluate(schedule, labels, outputs, judgments):
    planned = tuple(schedule)
    require(all(len(k)==3 and k[1] in CONDITIONS and k[2] in SYSTEMS for k in planned), "Invalid scheduled identity")
    require(len(set(planned))==len(planned), "Duplicate scheduled run")
    refs = index_unique(labels,lambda r:(r["question_id"],r["condition"]))
    actual = index_unique(outputs,key)
    reviews = index_unique(judgments,key)
    require(set(refs)=={(q,c) for q,c,s in planned}, "Reference coverage mismatch")
    require(set(actual)<=set(planned) and set(reviews)<=set(actual), "Unexpected run or judgment")
    rows = [score_run(k,refs[k[:2]],actual.get(k),reviews.get(k)) for k in planned]
    groups = {}
    for s in SYSTEMS:
        groups[s] = summarize([r for r in rows if r["system"]==s])
        for c in CONDITIONS:
            groups[s+"/"+c] = summarize([r for r in rows if r["system"]==s and r["condition"]==c])
        for cat in sorted({r["category"] for r in rows}):
            groups[s+"/"+cat] = summarize([r for r in rows if r["system"]==s and r["category"]==cat])
    contrasts = {}
    for a,b in (("A","B"),("B","C")):
        for field,eligible in (("supported",lambda r:r["answerable"]),("appropriate_abstention",lambda r:not r["answerable"])):
            contrasts[a+"->"+b+"/"+field] = paired(rows,field,"system",a,b,eligible)
    for s in SYSTEMS:
        subset = [r for r in rows if r["system"]==s]
        for field,eligible in (("supported",lambda r:r["answerable"]),("appropriate_abstention",lambda r:not r["answerable"])):
            contrasts[s+"/full->reduced/"+field] = paired(subset,field,"condition","full","reduced",eligible)
    return {"groups":groups,"paired_contrasts":contrasts,"rows":rows,
            "limitations":"Descriptive paired pilot; failures/unrun count as no success; condition contrasts restricted to common answerability strata."}
