"""Durable schedule journal sharing the mock quota ledger's SQLite database.

A claim commits before execution; an output commits after execution. A crash
between those transactions leaves an unresolved run and blocks automatic resume.
No network clients, credentials, gold labels or scientific execution authority.
"""
import json
import re

from backend.app.ai.phase4_comparison import schedule
from backend.app.ai.phase4_ledger import MockLedger, HostedLedger
from backend.app.ai.phase4_runner import BudgetStop


class _Journal:
    ledger_type = MockLedger
    environment = "mock_http_only"
    def __init__(self, ledger, experiment_pin):
        if not isinstance(ledger, self.ledger_type):
            raise ValueError("Mock ledger required")
        if type(experiment_pin) is not str or not re.fullmatch(r"[a-f0-9]{64}", experiment_pin):
            raise ValueError("Experiment SHA256 pin required")
        self.ledger = ledger
        self.planned = schedule()
        self.pin = experiment_pin
        serialized = json.dumps(self.planned, separators=(",", ":"))
        with ledger.transaction() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS journal_config (
                id INTEGER PRIMARY KEY CHECK(id=1), pin TEXT NOT NULL,
                schedule TEXT NOT NULL)""")
            db.execute("""CREATE TABLE IF NOT EXISTS journal_runs (
                idx INTEGER PRIMARY KEY, status TEXT NOT NULL
                    CHECK(status IN ('pending','completed','failed')),
                output TEXT,
                CHECK((status='pending' AND output IS NULL) OR
                      (status!='pending' AND output IS NOT NULL)))""")
            db.execute("INSERT OR IGNORE INTO journal_config VALUES (1,?,?)",
                       (experiment_pin, serialized))
            if db.execute("SELECT pin,schedule FROM journal_config WHERE id=1").fetchone() != (experiment_pin, serialized):
                raise ValueError("Journal experiment pin or schedule changed")

    def _next(self, db):
        rows = db.execute("SELECT idx,status FROM journal_runs ORDER BY idx").fetchall()
        if [i for i,_ in rows] != list(range(len(rows))) or len(rows)>len(self.planned):
            raise ValueError("Journal sequence corrupt")
        if any(s=="pending" for _,s in rows):
            raise BudgetStop("unresolved_run")
        return len(rows)

    def next_index(self):
        with self.ledger.transaction() as db:
            return self._next(db)

    def claim(self, identity):
        with self.ledger.transaction() as db:
            i = self._next(db)
            if i>=len(self.planned) or tuple(identity)!=self.planned[i]:
                raise ValueError("Run is not next scheduled identity")
            if db.execute("SELECT 1 FROM requests WHERE status!='ok' LIMIT 1").fetchone():
                raise BudgetStop("unresolved_or_failed_request")
            db.execute("INSERT INTO journal_runs VALUES (?,'pending',NULL)",(i,))
            return i

    def finish(self, i, output):
        if type(i) is not int or not 0<=i<len(self.planned):
            raise ValueError("Invalid run index")
        if (not isinstance(output,dict)
                or tuple(output.get(k) for k in ("question_id","condition","system"))!=self.planned[i]
                or output.get("execution_environment")!=self.environment
                or output.get("scientific_evaluation") is not False
                or type(output.get("hosted_requests")) is not int or output["hosted_requests"]<0
                or (self.environment=="mock_http_only" and output["hosted_requests"]!=0)
                or output.get("execution_status") not in ("completed","failed")
                or (output["execution_status"]=="failed" and output.get("abstained") is not None)
                or (output["execution_status"]=="completed" and type(output.get("abstained")) is not bool)):
            raise ValueError("Invalid mock output or identity")
        payload=json.dumps(output,ensure_ascii=False,allow_nan=False,sort_keys=True)
        with self.ledger.transaction() as db:
            cur=db.execute("UPDATE journal_runs SET status=?,output=? WHERE idx=? AND status='pending'",
                           (output["execution_status"],payload,i))
            if cur.rowcount!=1:
                raise ValueError("Unknown or finalized run")

    def snapshot(self):
        with self.ledger.transaction() as db:
            rows=db.execute("SELECT idx,status,output FROM journal_runs ORDER BY idx").fetchall()
        counts={s:sum(status==s for _,status,_ in rows) for s in ("pending","completed","failed")}
        return dict(experiment_pin=self.pin, schedule=[list(k) for k in self.planned],
                    outputs=[json.loads(raw) for _,_,raw in rows if raw is not None],
                    pending=[list(self.planned[i]) for i,s,_ in rows if s=="pending"],
                    execution_counts=counts, attempted=len(rows), planned=len(self.planned),
                    unrun=len(self.planned)-len(rows), hosted_requests=self.ledger.summary()["hosted_requests"],
                    scientific_evaluation=False, execution_environment=self.environment)


class MockJournal(_Journal):
    pass


class HostedJournal(_Journal):
    ledger_type = HostedLedger
    environment = "hosted_http"
