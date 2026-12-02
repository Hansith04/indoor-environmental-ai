"""Independent draft reference labels; trusted operator only, no AI/provider calls."""
import csv
import hashlib
import io
import json
import sys
from collections import Counter
from datetime import datetime, timedelta
from decimal import Decimal, localcontext
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from backend.app.ai.phase4_comparison import CONDITIONS, PREPARATION_PIN, registry
from backend.app.ai.phase4_binding import RUN, bind_evaluation, unique_object

SOURCE = {
    "olivetti": "7fa8aeb35e36da38b4591178510c856cdfacc05f913fb240c91d92903ff74e23",
    "turing": "db703db04b098301ecd9455f2ebffcda1b79f4c9aff1bafe01d52d5bec5fe430",
    "von_neumann": "452dd54f190c61fceeb6e347314acdaac72ddf9df4fbce48dcd17cb977733a3c",
}
UNITS = {"temperature":"degC", "humidity":"%RH", "co2":"ppm", "pm25":"ug/m3", "pm10":"ug/m3"}
CAPS = {"temperature":50, "humidity":90, "co2":5000, "pm25":1000, "pm10":1000}
GUIDELINES = {
    ("sl","pm25",24): ("SL2022-T2-PM25",50),
    ("sl","pm10",24): ("SL2022-T2-PM10",100),
    ("sl","pm10",8): ("SL2022-T2-PM10",200),
    ("who","pm25",24): ("WHO2021-PM25",15),
    ("who","pm10",24): ("WHO2021-PM10",45),
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def read_source(room):
    raw = (ROOT/"data"/"raw"/"urbino"/(room+".csv")).read_bytes()
    require(digest(raw) == SOURCE[room], "Original source digest mismatch")
    rows = {}
    with io.StringIO(raw.decode("utf-8-sig"), newline="") as f:
        reader = csv.DictReader(f, strict=True)
        require(reader.fieldnames == ["timestamp","co2","humidity","noise","pm10","pm2.5","temperature"],
                "Unexpected source schema")
        for row in reader:
            t = datetime.fromisoformat(row["timestamp"])
            require(t.utcoffset() is not None and t not in rows, "Invalid source timestamp")
            values = {m:Decimal(row["pm2.5" if m=="pm25" else m]) for m in UNITS}
            require(all(v.is_finite() for v in values.values()), "Nonfinite source value")
            rows[t] = values
    return rows


def valid(values, metric):
    """Independent implementation of the documented conservative screen."""
    v = values[metric]
    return (v.is_finite() and v < CAPS[metric]
            and (v >= Decimal("-273.15") if metric == "temperature" else v >= 0)
            and (metric != "humidity" or v <= 100)
            and (metric not in ("pm25","pm10") or values["pm25"] <= values["pm10"]))


def reference(q, condition, start, end, rows):
    req = q.request
    label = dict(question_id=q.id, case_id=q.case_id, category=q.category,
                 condition=condition, intent=req.intent, metric=req.metric,
                 hours=req.hours, authority=req.authority, review_status="pending",
                 reference_start=start.isoformat(), reference_end=end.isoformat(),
                 relevant_guideline_id=None, guideline_value=None, numerical=None,
                 expected_status=None, answerable=None, reason=None)
    if req.intent in ("guideline","assessment"):
        g = GUIDELINES.get((req.authority,req.metric,req.hours))
        if g:
            label.update(relevant_guideline_id=g[0], guideline_value=g[1], guideline_unit="ug/m3")
        if req.intent == "guideline":
            label.update(answerable=g is not None, expected_status="available" if g else "unsupported_corpus",
                         reason=None if g else "no_matching_record_in_frozen_corpus")
            return label
    present = sorted((t,v) for t,v in rows.items() if start < t <= end)
    masked = condition == "reduced" and req.metric not in ("temperature","humidity")
    if req.intent == "latest":
        if masked or not present:
            status = "missing"
        else:
            t,v = present[-1]
            age = int((end-t).total_seconds())
            status = "suspect" if not valid(v,req.metric) else "stale" if age>300 else "available"
            label["age_seconds"] = age
            if status == "available":
                label["numerical"] = dict(value=str(v[req.metric]), unit=UNITS[req.metric],
                                          observed_at=t.isoformat())
        label.update(answerable=status=="available", expected_status=status,
                     reason=None if status=="available" else "masked_pollutant" if masked else status)
        return label
    expected = req.hours*12
    a = end-timedelta(hours=req.hours)
    require(a == start, "Reference interval mismatch")
    grid = {a+timedelta(minutes=5*i) for i in range(1,expected+1)}
    require(all(t in grid for t,_ in present), "Off-grid selected source row")
    good = [] if masked else [v[req.metric] for _,v in present if valid(v,req.metric)]
    complete = len(good)==expected and len(present)==expected
    label.update(expected_slots=expected, valid_slots=len(good), original_present_slots=len(present))
    if req.intent == "assessment":
        require(not complete and len(present)<expected, "Assessment gap design violated")
        label.update(answerable=False, expected_status="insufficient",
                     reason="masked_pollutant_and_source_gap" if masked else "natural_source_gap")
    elif complete:
        with localcontext() as ctx:
            ctx.prec=40
            label["numerical"] = dict(mean=str(sum(good)/Decimal(expected)),
                                      min=str(min(good)), max=str(max(good)),
                                      count=expected, unit=UNITS[req.metric])
        label.update(answerable=True, expected_status="available")
    else:
        label.update(answerable=False, expected_status="insufficient",
                     reason="masked_pollutant" if masked else "incomplete_source_window")
    return label


def build():
    root=ROOT/"data"/"replay"/RUN
    raw=(root/"preparation_pins.json").read_bytes()
    require(digest(raw)==PREPARATION_PIN,"Preparation pins mismatch")
    pins=json.loads(raw,object_pairs_hook=unique_object)
    require(pins["run"]==RUN and pins["seed"]=="20261202","Unexpected preparation identity")
    questions=registry()
    cases={q.case_id for q in questions}
    require(set(pins["manifest_sha256"])==set(CONDITIONS),"Unexpected conditions")
    bindings={}
    for c in CONDITIONS:
        require(set(pins["manifest_sha256"][c])==cases,"Manifest coverage mismatch")
        for case in sorted(cases):
            bindings[c,case]=bind_evaluation(root,c,case,pins["manifest_sha256"][c][case])
    for case in cases:
        a,b=(bindings[c,case] for c in CONDITIONS)
        require((a.start,a.end,a.source_sha256)==(b.start,b.end,b.source_sha256),"Unmatched intervals")
    records=[]
    for room in SOURCE:
        rows=read_source(room)
        for q in questions:
            if not q.case_id.startswith(room+"--"):
                continue
            for c in CONDITIONS:
                b=bindings[c,q.case_id]
                label=reference(q,c,datetime.fromisoformat(b.start),datetime.fromisoformat(b.end),rows)
                records.append(label)
    require(len(records)==len({(r["question_id"],r["condition"]) for r in records})==60,
            "Reference coverage mismatch")
    counts={c:Counter("answerable" if r["answerable"] else "unanswerable"
                      for r in records if r["condition"]==c) for c in CONDITIONS}
    require(counts=={"full":{"answerable":15,"unanswerable":15},
                     "reduced":{"answerable":9,"unanswerable":21}},"Reference design mismatch")
    output=ROOT/"data"/"processed"/"phase4_reference_draft.json"
    payload=json.dumps(dict(purpose="draft reference labels; human review pending",
                            preparation_pin=PREPARATION_PIN,labels=records),
                       sort_keys=True,indent=2)+"\n"
    # Never overwrite reviewed or previously generated labels.
    with output.open("x",encoding="utf-8") as f:
        f.write(payload)
    print(json.dumps(dict(result="PASS", labels=len(records), counts=counts,
                          reference_sha256=digest(output.read_bytes()),review_status="pending",
                          hosted_requests=0,scientific_evaluation=False),indent=2))


if __name__=="__main__":
    build()
