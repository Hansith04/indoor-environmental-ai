"""Persistent MOCK quota accounting; no network client, credentials or authorization.

All reservations commit before dispatch. Rolling 24-hour limits are conservative
local ceilings, not provider billing or account entitlement. A pending or failed
request blocks further dispatch; recovery must be separately specified.
"""
from contextlib import contextmanager
from dataclasses import asdict, dataclass
import json
import math
from pathlib import Path
import sqlite3
import time

from backend.app.ai.phase4_runner import BudgetStop


@dataclass(frozen=True)
class PersistentLimits:
    groq_rpm: int
    nvidia_rpm: int
    groq_rpd: int
    nvidia_rpd: int
    groq_tpm_reservation: int
    groq_tpd_reservation: int
    groq_total: int
    nvidia_total: int

    def __post_init__(self):
        if any(type(v) is not int or v <= 0 for v in vars(self).values()):
            raise ValueError("Positive integer limits required")


class _Ledger:
    mode = "mock_only"
    def __init__(self, path, limits, *, clock=time.time):
        self.path = Path(path)
        if self.path.is_symlink() or not self.path.parent.is_dir():
            raise ValueError("Invalid ledger path")
        if not isinstance(limits, PersistentLimits):
            raise ValueError("Persistent limits required")
        self.limits, self.clock = limits, clock
        settings = json.dumps(asdict(limits), sort_keys=True)
        with self.transaction() as db:
            db.execute("CREATE TABLE IF NOT EXISTS settings (id INTEGER PRIMARY KEY CHECK(id=1), mode TEXT NOT NULL, limits TEXT NOT NULL)")
            db.execute("""CREATE TABLE IF NOT EXISTS requests (
                id INTEGER PRIMARY KEY, provider TEXT NOT NULL,
                stamp REAL NOT NULL, reservation INTEGER NOT NULL,
                status TEXT NOT NULL CHECK(status IN ('pending','ok','failed')))""")
            db.execute("INSERT OR IGNORE INTO settings VALUES (1, ?, ?)", (self.mode, settings))
            if db.execute("SELECT mode, limits FROM settings WHERE id=1").fetchone() != (self.mode, settings):
                raise ValueError("Ledger mode or budget changed")

    @contextmanager
    def transaction(self):
        db = sqlite3.connect(self.path, timeout=5, isolation_level=None)
        try:
            db.execute("PRAGMA synchronous=FULL")
            db.execute("BEGIN IMMEDIATE")
            yield db
            db.commit()
        except BaseException:
            db.rollback()
            raise
        finally:
            db.close()

    def reserve(self, provider, reservation=0):
        if (provider not in ("groq","nvidia") or type(reservation) is not int
                or reservation < 0 or (provider=="groq" and reservation==0)
                or (provider=="nvidia" and reservation!=0)):
            raise ValueError("Invalid reservation")
        with self.transaction() as db:
            now = self.clock()
            if type(now) not in (int,float) or not math.isfinite(now) or now < 0:
                raise BudgetStop("invalid_clock")
            last = db.execute("SELECT MAX(stamp) FROM requests").fetchone()[0]
            if last is not None and now < last:
                raise BudgetStop("clock_rollback")
            if db.execute("SELECT 1 FROM requests WHERE status!='ok' LIMIT 1").fetchone():
                raise BudgetStop("unresolved_or_failed_request")
            def totals(since=None):
                sql = "SELECT COUNT(*), COALESCE(SUM(reservation),0) FROM requests WHERE provider=?"
                args = (provider,)
                if since is not None:
                    sql += " AND stamp>?"
                    args += (since,)
                return db.execute(sql,args).fetchone()
            total, _ = totals()
            daily, daily_res = totals(now-86400)
            minute, minute_res = totals(now-60)
            for current, cap, reason in (
                    (total+1,getattr(self.limits,provider+"_total"),"total"),
                    (daily+1,getattr(self.limits,provider+"_rpd"),"rpd"),
                    (minute+1,getattr(self.limits,provider+"_rpm"),"rpm")):
                if current > cap:
                    raise BudgetStop(provider+"_"+reason+"_cap")
            if provider == "groq":
                if minute_res+reservation > self.limits.groq_tpm_reservation:
                    raise BudgetStop("groq_tpm_reservation_cap")
                if daily_res+reservation > self.limits.groq_tpd_reservation:
                    raise BudgetStop("groq_tpd_reservation_cap")
            return db.execute("INSERT INTO requests(provider,stamp,reservation,status) VALUES (?,?,?,'pending')",
                              (provider,now,reservation)).lastrowid

    def finish(self, request_id, *, success):
        if type(request_id) is not int or type(success) is not bool:
            raise ValueError("Invalid completion")
        with self.transaction() as db:
            row = db.execute("UPDATE requests SET status=? WHERE id=? AND status='pending'",
                             ("ok" if success else "failed",request_id))
            if row.rowcount != 1:
                raise ValueError("Unknown or finalized request")

    def summary(self):
        with self.transaction() as db:
            rows = db.execute("SELECT provider,status,COUNT(*),SUM(reservation) FROM requests GROUP BY provider,status ORDER BY provider,status").fetchall()
        return {"mode":self.mode,"records":[dict(provider=p,status=s,count=n,reservation=r)
                for p,s,n,r in rows],"hosted_requests":0 if self.mode=="mock_only" else sum(n for _,_,n,_ in rows),
                "scientific_evaluation":False}


class MockLedger(_Ledger):
    mode = "mock_only"


class HostedLedger(_Ledger):
    mode = "hosted_only"
