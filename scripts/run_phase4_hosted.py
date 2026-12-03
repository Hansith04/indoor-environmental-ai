"""Local operator CLI: explicit approval, freeze, quota-controlled hosted execution.
Authorization records and outputs remain in ignored data/processed.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
from datetime import date
import fcntl

import httpx

from preflight_phase4 import ROOT, git, digest, implementation_pins, make_candidate, reference_audit
from backend.app.ai.phase4_binding import RUN, bind_evaluation, unique_object
from backend.app.ai.phase4_comparison import PREPARATION_PIN
from backend.app.ai.phase4_hosted import KEY_NAMES, run_hosted_batch, validate_limits
from backend.app.ai.phase4_ledger import HostedLedger, PersistentLimits
from backend.app.ai.phase4_journal import HostedJournal

DIR = ROOT/"data/processed"
APPROVAL = DIR/"phase4_authorization.json"
FROZEN = DIR/"phase4_frozen.json"
DB = DIR/"phase4_hosted.sqlite"
WORKSHEET = DIR/"phase4_reference_review.csv"
REFERENCE = DIR/"phase4_reference_draft.json"
CORPUS = ROOT/"knowledge_base/seed_guidelines.json"
REPLAY = ROOT/"data/replay"/RUN
SPOT = {"OL-N2","TU-N2","VN-C1","TU-M2","OL-G1","VN-X1"}


def read(path):
    if path.is_symlink():
        raise ValueError("Symlink rejected")
    return json.loads(path.read_text(),object_pairs_hook=unique_object)


def write_new(path,obj):
    with path.open("x",encoding="utf-8") as f:
        json.dump(obj,f,indent=2,allow_nan=False)


def canonical(obj):
    return digest(json.dumps(obj,sort_keys=True,separators=(",",":")).encode())


def require(ok,message):
    if not ok:
        raise ValueError(message)


def validate_approval(a, candidate, audit):
    require(a["candidate_sha256"]==candidate["candidate_sha256"],"Candidate digest mismatch")
    require(a["supervisor_approved"] is True and a["rubric_approved"] is True
            and a["synthetic_tests_passed"] is True,"Approval or test acceptance missing")
    for key in ("supervisor","approval_date","approval_evidence","operator","quota_evidence"):
        require(isinstance(a[key],str) and bool(a[key].strip()),"Approval evidence missing")
    require(date.fromisoformat(a["approval_date"])<=date.today(),"Future approval date")
    require(a["groq_free_only"] is True and a["nvidia_free_only"] is True
            and a["no_paid_fallback"] is True,"Free-only account confirmation missing")
    require(a["quota_verified_date"]==date.today().isoformat(),"Verify account quotas today")
    require(a["review_method"] in ("all_labels","approved_spot_check"),"Unknown review method")
    decisions = audit["recorded_student_decisions"]
    if a["review_method"]=="all_labels":
        require(decisions["approved"]==60,"Full review incomplete")
    else:
        require(isinstance(a["independent_reviewer"],str) and bool(a["independent_reviewer"].strip())
                and a["independent_reviewer"].strip()!=a["operator"].strip()
                and isinstance(a["spot_check_evidence"],str) and bool(a["spot_check_evidence"].strip())
                and a["spot_check_scope_confirmed"] is True
                and set(a["spot_checked_pairs"])==SPOT and a["spot_check_no_discrepancies"] is True,
                "Independent spot-check evidence incomplete")
    return validate_limits(PersistentLimits(**a["limits"]))


def template():
    write_new(APPROVAL,dict(candidate_sha256="",supervisor_approved=False,rubric_approved=False,
        synthetic_tests_passed=False,supervisor="",approval_date="",approval_evidence="",
        operator="",review_method="",independent_reviewer="",spot_check_evidence="",
        spot_check_scope_confirmed=False,spot_checked_pairs=[],spot_check_no_discrepancies=False,
        groq_free_only=False,nvidia_free_only=False,no_paid_fallback=False,quota_verified_date="",
        quota_evidence="",limits={k:0 for k in PersistentLimits.__dataclass_fields__}))
    print("Blank authorization template created; not authorization.")


def freeze():
    require(not git("status","--porcelain"),"Working tree must be clean")
    require(not DB.exists(),"Existing hosted ledger; do not refreeze")
    revision = git("rev-parse","HEAD")
    pins = implementation_pins()
    audit = reference_audit()
    keys = {k:bool(os.getenv(k,"").strip()) for k in KEY_NAMES.values()}
    candidate = make_candidate(audit,pins,keys,revision)
    a = read(APPROVAL)
    validate_approval(a,candidate,audit)
    require(all(keys.values()),"Provider keys missing")
    require(not git("status","--porcelain") and git("rev-parse","HEAD")==revision
            and implementation_pins()==pins,"Implementation changed during freeze")
    body = dict(candidate=candidate,audit=audit,implementation=pins,authorization=a)
    write_new(FROZEN,dict(body=body,experiment_pin=canonical(body)))
    print(json.dumps({"result":"FROZEN_OPERATOR_ATTESTATION","experiment_pin":canonical(body),
                      "planned":180,"hosted_requests":0}))


def verify_frozen():
    record = read(FROZEN)
    body = record["body"]
    require(canonical(body)==record["experiment_pin"],"Frozen digest mismatch")
    require(not git("status","--porcelain") and git("rev-parse","HEAD")==body["candidate"]["code_revision"]
            and implementation_pins()==body["implementation"],"Frozen code changed")
    audit = body["audit"]
    for path,key in ((WORKSHEET,"worksheet_sha256"),(REFERENCE,"reference_sha256"),(CORPUS,"corpus_sha256")):
        require(not path.is_symlink() and digest(path.read_bytes())==audit[key],"Frozen artifact changed")
    raw = (REPLAY/"preparation_pins.json").read_bytes()
    require(digest(raw)==PREPARATION_PIN,"Replay preparation pin changed")
    pins = json.loads(raw,object_pairs_hook=unique_object)
    a = body["authorization"]
    # Freeze-time attestations are pinned; fresh per-batch confirmation is separate.
    require(a["supervisor_approved"] is True and a["groq_free_only"] is True
            and a["nvidia_free_only"] is True and a["no_paid_fallback"] is True,"Authorization missing")
    limits = validate_limits(PersistentLimits(**a["limits"]))
    return record["experiment_pin"],limits,pins


def execute(max_runs):
    pin,limits,pins = verify_frozen()
    keys = {p:os.getenv(k,"").strip() for p,k in KEY_NAMES.items()}
    require(all(keys.values()),"Provider keys missing")
    # One local operator process; never reset or replace the ledger to resume.
    ledger = HostedLedger(DB,limits)
    journal = HostedJournal(ledger,pin)
    with httpx.Client(timeout=60,follow_redirects=False,trust_env=False,
                      transport=httpx.HTTPTransport(retries=0,trust_env=False)) as client:
        def sender(provider,req):
            return client.post(str(req.url),content=req.content,
                headers={"Authorization":"Bearer "+keys[provider],"Content-Type":"application/json"})
        def binding(q,c):
            return bind_evaluation(REPLAY,c,q.case_id,pins["manifest_sha256"][c][q.case_id])
        result = run_hosted_batch(journal,binding,sender,max_runs=max_runs)
    # Journal is canonical. Exclusive per-progress export, never overwrite evidence.
    out = DIR/("phase4_hosted_"+str(result["attempted"])+".json")
    if not out.exists():
        write_new(out,result)
    print(json.dumps({k:result[k] for k in ("planned","attempted","unrun","execution_counts",
                    "hosted_requests","stop_reason","ledger")},indent=2))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    modes=p.add_mutually_exclusive_group(required=True)
    modes.add_argument("--template",action="store_true")
    modes.add_argument("--freeze",action="store_true")
    modes.add_argument("--run",action="store_true")
    p.add_argument("--max-runs",type=int,default=3)
    p.add_argument("--confirm-free-tier-now",action="store_true")
    args=p.parse_args()
    if args.template:
        template()
        return
    with (DIR/"phase4_hosted.lock").open("a") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        if args.freeze:
            freeze()
        else:
            require(args.confirm_free_tier_now,"Recheck both free accounts and remaining quota before each batch")
            execute(args.max_runs)


if __name__=="__main__":
    try:
        main()
    except Exception as exc:
        print(json.dumps({"result":"STOP","failure_type":type(exc).__name__,
                          "note":"Inspect local journal; do not retry unresolved or failed requests."}))
        sys.exit(1)
