"""Read-only operator preflight. No network, authorization or held-out inference."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from backend.app.ai.phase4_comparison import PREPARATION_PIN, schedule
from backend.app.ai.phase4_runner import upper_bounds
from backend.app.ai.provider_check import EMBED, LLM
from audit_phase4_reference_batch import run as reference_audit


def git(*args):
    return subprocess.check_output(["git",*args],cwd=ROOT).decode().strip()


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def implementation_pins():
    # Pin tracked implementation, requirements, corpus, operator scripts, and
    # proposed protocol, not the changing living handoff. Never hash secrets.
    paths=git("ls-files","backend","scripts","knowledge_base/seed_guidelines.json",
              "docs/PHASE4_PROTOCOL_CANDIDATE.md").splitlines()
    result={}
    for name in paths:
        p=ROOT/name
        if p.is_symlink() or not p.is_file():
            raise ValueError("Missing or symlinked tracked implementation file")
        result[name]=digest(p.read_bytes())
    if not result:
        raise ValueError("No implementation files found")
    return result


def make_candidate(audit, pins, keys, revision):
    if (audit.get("result")!="PASS" or audit.get("labels_machine_checked")!=60
            or audit.get("worksheet_modified") is not False):
        raise ValueError("Reference integrity audit did not pass")
    decisions=audit["recorded_student_decisions"]
    if (set(decisions)!={"approved","pending","needs_correction"}
            or any(type(v) is not int or v<0 for v in decisions.values())
            or sum(decisions.values())!=60 or decisions["needs_correction"]):
        raise ValueError("Reference decisions inconsistent or corrections unresolved")
    if not pins:
        raise ValueError("Implementation pins required")
    candidate=dict(version=1, status="proposal_only", code_revision=revision,
        implementation_sha256=pins, preparation_sha256=PREPARATION_PIN,
        reference_sha256=audit["reference_sha256"], corpus_sha256=audit["corpus_sha256"],
        worksheet_sha256=audit["worksheet_sha256"],
        schedule_sha256=digest(json.dumps(schedule(),separators=(",",":")).encode()),
        planned_runs=len(schedule()), provider_request_upper_bounds=upper_bounds(),
        llm=LLM, embedding=EMBED, temperature=0, reasoning_effort="low",
        max_completion_tokens=1024, retrieval_k=2, repetitions=1)
    pin=digest(json.dumps(candidate,sort_keys=True,separators=(",",":")).encode())
    return dict(result="PASS_READINESS_ONLY", candidate_sha256=pin,
        code_revision=revision, implementation_files=len(pins),
        planned_runs=candidate["planned_runs"], provider_request_upper_bounds=upper_bounds(),
        reference_consistency="PASS", labels_machine_checked=60,
        recorded_student_decisions=decisions, credential_presence=keys,
        account_quota_verified=False, independent_review_verified=False,
        protocol_frozen=False, heldout_execution_authorized=False,
        remaining_gates=["researcher authorization of audited pilot and symmetric rubric",
            "free-only account confirmation, residual NVIDIA daily quota uncertainty accepted",
            "runtime acceptance of amended gate and final protocol freeze"],
        hosted_requests=0, scientific_evaluation=False)


def main():
    if git("status","--porcelain"):
        raise ValueError("Tracked working tree or untracked files not clean")
    revision=git("rev-parse","HEAD")
    pins=implementation_pins()
    audit=reference_audit()
    if git("status","--porcelain") or git("rev-parse","HEAD")!=revision or implementation_pins()!=pins:
        raise ValueError("Repository changed during preflight")
    keys={name:bool(os.getenv(name,"").strip()) for name in ("GROQ_API_KEY","NVIDIA_API_KEY")}
    print(json.dumps(make_candidate(audit,pins,keys,revision),indent=2))


if __name__=="__main__":
    try:
        main()
    except (ValueError, OSError, KeyError, TypeError, subprocess.CalledProcessError) as exc:
        # Do not print exception text that could include local paths or evidence.
        print(json.dumps(dict(result="FAIL",failure_type=type(exc).__name__,
            hosted_requests=0,heldout_execution_authorized=False)))
        sys.exit(1)
