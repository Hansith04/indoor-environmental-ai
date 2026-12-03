"""Sequential quota-guarded MOCK experiment runner; no real transport or keys."""
from collections import Counter, deque
from dataclasses import dataclass
import json
import time

from backend.app.ai.phase4_comparison import registry, schedule, run_mock_case
from backend.app.ai.provider_check import CHAT_BASE, EMBED_BASE, LLM, EMBED


class BudgetStop(RuntimeError):
    pass


@dataclass(frozen=True)
class Limits:
    groq_requests: int
    nvidia_requests: int
    groq_rpm: int
    nvidia_rpm: int
    groq_token_reservation: int

    def __post_init__(self):
        if any(type(x) is not int or x <= 0 for x in vars(self).values()):
            raise ValueError("Positive integer mock budget required")


class Guard:
    """Per-session counters, rolling-minute request limit and conservative
    serialized-payload byte + completion reservation (not actual tokenizer).
    Count before dispatch, even on errors; never retry or sleep.
    """
    def __init__(self, limits, clock=time.monotonic):
        self.limits, self.clock = limits, clock
        self.counts = Counter()
        self.recent = {"groq": deque(), "nvidia": deque()}
        self.reserved = 0
        self.stop_reason = None

    def stop(self, reason):
        self.stop_reason = self.stop_reason or reason
        raise BudgetStop(self.stop_reason)

    def request(self, handler, req):
        if self.stop_reason:
            self.stop(self.stop_reason)
        endpoint = str(req.url)
        mapping = {CHAT_BASE + "/chat/completions": ("groq", LLM),
                   EMBED_BASE + "/embeddings": ("nvidia", EMBED)}
        if req.method != "POST" or endpoint not in mapping:
            self.stop("unexpected_endpoint")
        provider, model = mapping[endpoint]
        data = json.loads(req.content)
        if data.get("model") != model:
            self.stop("unexpected_model")
        now = self.clock()
        recent = self.recent[provider]
        while recent and now - recent[0] >= 60:
            recent.popleft()
        if self.counts[provider] >= getattr(self.limits, provider + "_requests"):
            self.stop(provider + "_request_cap")
        if len(recent) >= getattr(self.limits, provider + "_rpm"):
            self.stop(provider + "_rpm_cap")
        if provider == "groq":
            cap = data.get("max_completion_tokens")
            if type(cap) is not int or not 0 < cap <= 1024:
                self.stop("invalid_completion_cap")
            reserve = len(req.content) + cap
            if self.reserved + reserve > self.limits.groq_token_reservation:
                self.stop("groq_reservation_cap")
            self.reserved += reserve
        self.counts[provider] += 1
        recent.append(now)
        try:
            response = handler(req)
        except BudgetStop as exc:
            self.stop_reason = str(exc)
            raise
        except Exception:
            self.stop_reason = "transport_failure"
            raise
        if response.status_code >= 400:
            self.stop_reason = "http_" + str(response.status_code)
        return response


def upper_bounds():
    """Conservative scheduled request upper bound; not observed traffic."""
    questions = {q.id: q for q in registry()}
    counts = Counter()
    for qid, _, system in schedule():
        counts["groq"] += 2 if system == "C" else 1
        if system != "A" and questions[qid].request.intent in ("guideline", "assessment"):
            counts["nvidia"] += 2
    return dict(counts)


def run_mock_experiment(limits, binding_for, handler_for, *, max_runs=180, clock=time.monotonic, ledger=None, journal=None):
    """Run the fixed schedule prefix only, using caller-supplied synthetic bindings
    and MockTransport handlers. Never read reference labels or provider credentials.
    Return partial output on quota/provider stop; optional durable mock resume.
    """
    if type(max_runs) is not int or not 1 <= max_runs <= len(schedule()):
        raise ValueError("Invalid run limit")
    guard = Guard(limits, clock)
    if ledger is not None:
        from backend.app.ai.phase4_ledger import MockLedger
        if not isinstance(ledger, MockLedger):
            raise ValueError("Mock ledger required")

    start = 0
    if journal is not None:
        from backend.app.ai.phase4_journal import MockJournal
        if not isinstance(journal, MockJournal) or journal.ledger is not ledger:
            raise ValueError("Journal requires shared ledger instance")
        start = journal.next_index()

    def dispatch(handler, req):
        if ledger is None:
            return handler(req)
        provider = "groq" if str(req.url) == CHAT_BASE + "/chat/completions" else "nvidia"
        reserve = len(req.content) + json.loads(req.content)["max_completion_tokens"] if provider=="groq" else 0
        i = ledger.reserve(provider, reserve)
        try:
            response = handler(req)
        except BaseException:
            ledger.finish(i, success=False)
            raise
        ledger.finish(i, success=200 <= response.status_code < 300)
        return response

    rows = []
    questions = {q.id: q for q in registry()}
    for identity in schedule()[start:start+max_runs]:
        qid, condition, system = identity
        binding = binding_for(questions[qid], condition)
        handler = handler_for(identity)
        run_index = journal.claim(identity) if journal is not None else None
        row = run_mock_case(qid, condition, system, binding,
                            lambda req: guard.request(lambda r: dispatch(handler, r), req))
        if journal is not None:
            journal.finish(run_index,row)
        rows.append(row)
        if guard.stop_reason:
            break
    if journal is not None:
        return journal.snapshot() | dict(session_attempted=len(rows),
                session_mock_attempts=dict(guard.counts), groq_reservation=guard.reserved,
                stop_reason=guard.stop_reason, ledger=ledger.summary())
    return dict(schedule=[list(k) for k in schedule()], outputs=rows,
                planned=len(schedule()), attempted=len(rows), unrun=len(schedule())-len(rows),
                mock_requests=dict(guard.counts), groq_reservation=guard.reserved,
                stop_reason=guard.stop_reason, hosted_requests=0,
                scientific_evaluation=False, execution_environment="mock_http_only")
