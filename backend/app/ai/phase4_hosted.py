"""Quota-guarded comparative dispatch. No credential loading or authorization here."""
import json
import time

import httpx

from backend.app.ai.phase4_baselines import run_baseline
from backend.app.ai.phase4_binding import EvaluationBinding, validate_case_request
from backend.app.ai.phase4_comparison import _run_agent, registry, schedule
from backend.app.ai.phase4_journal import HostedJournal
from backend.app.ai.phase4_ledger import HostedLedger, PersistentLimits
from backend.app.ai.phase4_runner import BudgetStop, upper_bounds
from backend.app.ai.provider_check import CHAT_BASE, EMBED_BASE, LLM, EMBED


ENDPOINTS = {CHAT_BASE+"/chat/completions": ("groq", LLM),
             EMBED_BASE+"/embeddings": ("nvidia", EMBED)}
KEY_NAMES = {"groq":"GROQ_API_KEY", "nvidia":"NVIDIA_API_KEY"}


def validate_limits(limits):
    if not isinstance(limits, PersistentLimits):
        raise ValueError("Persistent quota limits required")
    ceilings = upper_bounds()
    if (limits.groq_total > ceilings["groq"] or limits.nvidia_total > ceilings["nvidia"]
            or limits.groq_rpm > 30 or limits.groq_rpd > 1000
            or limits.groq_tpm_reservation > 8000 or limits.groq_tpd_reservation > 200000):
        raise ValueError("Local budget exceeds public free-plan or experiment ceiling")
    if limits.groq_tpm_reservation > limits.groq_tpd_reservation:
        raise ValueError("Inconsistent token budgets")
    return limits


def check_headroom(ledger, question, system):
    """Reserve room for worst-case run daily/lifetime traffic before claiming.
    Minute quota is paced per request; not a promise of account entitlement.
    """
    limits = ledger.limits
    needs = {"groq": 2 if system=="C" else 1,
             "nvidia": 2 if system!="A" and question.request.intent in ("guideline","assessment") else 0}
    with ledger.transaction() as db:
        now = ledger.clock()
        if db.execute("SELECT 1 FROM requests WHERE status!='ok' LIMIT 1").fetchone():
            raise BudgetStop("unresolved_or_failed_request")
        for provider, n in needs.items():
            if not n:
                continue
            total = db.execute("SELECT COUNT(*) FROM requests WHERE provider=?", (provider,)).fetchone()[0]
            daily, reserved = db.execute("SELECT COUNT(*),COALESCE(SUM(reservation),0) FROM requests WHERE provider=? AND stamp>?",
                (provider,now-86400)).fetchone()
            if total+n>getattr(limits,provider+"_total") or daily+n>getattr(limits,provider+"_rpd"):
                raise BudgetStop(provider+"_run_headroom")
            if provider=="groq" and reserved+n*limits.groq_tpm_reservation>limits.groq_tpd_reservation:
                raise BudgetStop("groq_daily_run_headroom")


class Dispatch:
    """Fixed endpoints, separate credentials, durable pre-send reservation.
    Wait only for local rolling-minute limits before a first send, never retry a send.
    """
    def __init__(self, ledger, sender, *, sleep=time.sleep):
        if not isinstance(ledger, HostedLedger):
            raise ValueError("Hosted ledger required")
        self.ledger, self.sender, self.sleep = ledger, sender, sleep
        self.stop_reason = None
        self.attempts = 0
        self.pacing_seconds = 0

    def stop(self, reason):
        self.stop_reason = self.stop_reason or reason
        raise BudgetStop(self.stop_reason)

    def __call__(self, req):
        if self.stop_reason:
            self.stop(self.stop_reason)
        if req.method!="POST" or str(req.url) not in ENDPOINTS:
            self.stop("unexpected_endpoint")
        provider, model = ENDPOINTS[str(req.url)]
        payload = json.loads(req.content)
        if payload.get("model")!=model:
            self.stop("unexpected_model")
        reserve = 0
        if provider=="groq":
            if (payload.get("max_completion_tokens")!=1024 or payload.get("temperature")!=0
                    or payload.get("reasoning_effort")!="low" or payload.get("stream") is not False):
                self.stop("unexpected_generation_settings")
            # Bytes plus completion and explicit framing margin, not a verified tokenizer.
            reserve = len(req.content)+1024+256
            if reserve>self.ledger.limits.groq_tpm_reservation:
                self.stop("single_request_exceeds_tpm_reservation")
        elif (payload.get("dimensions")!=2048 or payload.get("truncate")!="NONE"
                or payload.get("input_type") not in ("query","passage")):
            self.stop("unexpected_embedding_settings")
        for attempt in range(2):
            try:
                request_id = self.ledger.reserve(provider,reserve)
                break
            except BudgetStop as exc:
                if attempt==0 and str(exc) in (provider+"_rpm_cap","groq_tpm_reservation_cap"):
                    self.sleep(61)
                    self.pacing_seconds += 61
                    continue
                self.stop(str(exc))
        self.attempts += 1
        try:
            response = self.sender(provider, req)
            if not 200<=response.status_code<300:
                self.stop("http_"+str(response.status_code))
            body = response.json()
            returned = body.get("model")
            if returned not in (None, model) or (provider=="groq" and returned!=model):
                self.stop("unexpected_returned_model")
            if provider=="groq":
                usage = body.get("usage")
                total = usage.get("total_tokens") if isinstance(usage,dict) else None
                if type(total) is not int or not 0<total<=reserve:
                    self.stop("missing_or_excess_token_usage")
        except BaseException:
            self.ledger.finish(request_id,success=False)
            self.stop_reason = self.stop_reason or "transport_or_response_failure"
            raise
        self.ledger.finish(request_id,success=True)
        return response


def run_hosted_batch(journal, binding_for, sender, *, max_runs, sleep=time.sleep):
    if not isinstance(journal, HostedJournal) or type(max_runs) is not int or not 1<=max_runs<=180:
        raise ValueError("Hosted journal and bounded batch required")
    ledger = journal.ledger
    validate_limits(ledger.limits)
    start = journal.next_index()
    questions = {q.id:q for q in registry()}
    stop = None
    for identity in schedule()[start:start+max_runs]:
        qid, condition, system = identity
        q = questions[qid]
        try:
            check_headroom(ledger,q,system)
        except BudgetStop as exc:
            stop = str(exc)
            break
        binding = binding_for(q,condition)
        if (not isinstance(binding,EvaluationBinding) or binding.case_id!=q.case_id
                or binding.condition!=condition):
            raise ValueError("Question/binding mismatch")
        validate_case_request(binding,q.request)
        i = journal.claim(identity)
        dispatch = Dispatch(ledger,sender,sleep=sleep)
        started = time.perf_counter()
        with httpx.Client(transport=httpx.MockTransport(dispatch),trust_env=False) as nv, \
             httpx.Client(transport=httpx.MockTransport(dispatch),trust_env=False) as gr:
            if system=="C":
                result = _run_agent(binding,q.request,nv,gr)
            else:
                result = run_baseline(system,binding,q.request,nv,gr)
                result["retrieval_attempted"] = any(e["provider"]=="nvidia" for e in result["provider_audit"])
                result["accepted_guideline_ids"] = None
        if dispatch.stop_reason or any(e["status"]=="failed" for e in result["provider_audit"]):
            result.update(execution_status="failed",abstained=None,answer=None,
                          failure_stage=result.get("failure_stage") or "provider",
                          failure_type=result.get("failure_type") or "ProviderFailure")
            stop = dispatch.stop_reason or "provider_audit_failure"
        result.update(question_id=qid,category=q.category,condition=condition,repetition=1,
                      execution_environment="hosted_http",hosted_requests=dispatch.attempts,
                      scientific_evaluation=False,quota_pacing_seconds=dispatch.pacing_seconds,
                      end_to_end_seconds=round(time.perf_counter()-started,6))
        journal.finish(i,result)
        if stop:
            break
    return journal.snapshot() | {"stop_reason":stop,"ledger":ledger.summary()}
