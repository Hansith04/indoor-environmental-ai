"""Phase 3A offline, bounded development replay graph; no hosted generation."""
import argparse
import hashlib
import json
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta
from pathlib import Path
from typing import TypedDict

from backend.app.telemetry.store import EvidenceTools, Stream, UNITS, utc

ROOT = Path(__file__).resolve().parents[3]
RUN = "urbino-v1-development-01"
DOI = "10.5281/zenodo.17487080"
SNAPSHOT = "2026-11-30T09:38:48.650511+00:00"
HASHES = {
    "full": "7ab634775dd08fa64938ecb966f0e7536d0ac64e5f82cbbc2017bd10b2fb0985",
    "reduced": "9253d85e78c667ae7bc6c6263b8e9dee7866eff97c343c715c21026c1162bf8c",
}
ROOMS = {"olivetti": ("00:35", "01:35"), "turing": ("00:00", "01:00"),
         "von_neumann": ("00:15", "01:15")}
SOURCE_HASHES = {
    "olivetti": "7fa8aeb35e36da38b4591178510c856cdfacc05f913fb240c91d92903ff74e23",
    "turing": "db703db04b098301ecd9455f2ebffcda1b79f4c9aff1bafe01d52d5bec5fe430",
    "von_neumann": "452dd54f190c61fceeb6e347314acdaac72ddf9df4fbce48dcd17cb977733a3c",
}
TOOLS = {"latest": ("latest",), "window": ("window",),
         "guideline": ("guidelines",), "assessment": ("window", "guidelines")}


@dataclass(frozen=True)
class Request:
    # Trusted application inputs, not untrusted LLM arguments.
    intent: str
    metric: str
    hours: int = 1
    authority: str = "sl"

    def __post_init__(self):
        if self.intent not in TOOLS or self.metric not in UNITS:
            raise ValueError("Unsupported intent or metric")
        if type(self.hours) is not int or self.hours not in (1, 8, 24):
            raise ValueError("Allowed windows: 1, 8, 24 hours")
        if self.authority not in ("sl", "who"):
            raise ValueError("Unknown guideline authority")


@dataclass(frozen=True)
class Binding:
    tools: EvidenceTools
    condition: str
    start: str
    end: str
    database_sha256: str
    source_sha256: str

    def provenance(self):
        return {"condition": self.condition, "stream": asdict(self.tools.stream),
                "snapshot_at": self.tools.snapshot_at, "slice_start_exclusive": self.start,
                "slice_end_inclusive": self.end, "database_sha256": self.database_sha256,
                "source_sha256": self.source_sha256, "cadence_seconds": 300,
                "purpose": "development only; historical replay, not live"}


def bind_replay(condition, room, root=ROOT):
    """Read only the selected frozen DB. root is a trusted test/application parameter."""
    if condition not in HASHES or room not in ROOMS:
        raise ValueError("Unknown condition or room")
    folder = Path(root) / "data" / "replay" / RUN
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    if (manifest["run"] != RUN or manifest["doi"] != DOI
            or manifest["provenance"] != "historical replay, not live"
            or manifest["cadence_seconds"] != 300 or utc(manifest["snapshot_at"]) != SNAPSHOT):
        raise ValueError("Unexpected replay manifest")
    stream = Stream(room, "published-classroom-stream", DOI, "replay", RUN)
    start, end = (utc(f"2024-01-01T{t}:00+00:00") for t in ROOMS[room])
    cases = [c for c in manifest["cases"] if c["stream"]["room"] == room]
    if len(cases) != 1:
        raise ValueError("Expected exactly one bound case")
    case = cases[0]
    if (case["stream"] != asdict(stream) or utc(case["start_exclusive"]) != start
            or utc(case["end_inclusive"]) != end or case["expected_slots"] != 12
            or case["source_sha256"] != SOURCE_HASHES[room]):
        raise ValueError("Unexpected replay case")
    filename = condition + ".sqlite"
    path = folder / filename
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != HASHES[condition] or digest != manifest["database_sha256"][filename]:
        raise ValueError("Frozen database hash mismatch")
    return Binding(EvidenceTools(path, stream, SNAPSHOT), condition, start, end,
                   digest, SOURCE_HASHES[room])


def default_plan(request):
    return list(TOOLS[request.intent])


def validate_plan(request, plan):
    # Exact required coverage: no omitted tools, duplicates, arbitrary arguments, or extras.
    required = TOOLS[request.intent]
    if (not isinstance(plan, (list, tuple)) or len(plan) != len(required)
            or any(type(x) is not str for x in plan) or set(plan) != set(required)):
        raise ValueError("Invalid or incomplete tool plan")
    return list(plan)


def guideline_id(request):
    if request.metric not in ("pm25", "pm10"):
        return None
    suffix = "PM25" if request.metric == "pm25" else "PM10"
    if request.authority == "sl" and (request.hours == 24 or
                                      (request.hours == 8 and request.metric == "pm10")):
        return "SL2022-T2-" + suffix
    if request.authority == "who" and request.hours == 24:
        return "WHO2021-" + suffix
    return None


def guideline_query(request):
    authority = "Sri Lankan office and public places" if request.authority == "sl" else "WHO"
    metric = {"pm25": "PM2.5", "pm10": "PM10"}.get(request.metric, request.metric)
    return f"{authority} {metric} {request.hours}-hour guideline"


def retrieve_guidelines(request, retrieve, corpus):
    expected = guideline_id(request)
    if expected is None:
        return []
    # Only accept exact source-labelled corpus records for this metric, authority and period.
    trusted = corpus[expected]
    for doc in retrieve(guideline_query(request)):
        if (doc.metadata.get("id") == expected and doc.page_content == trusted["text"]
                and all(doc.metadata.get(k) == trusted[k] for k in ("title", "url", "locator"))):
            return [dict(trusted)]
    return []


def telemetry(binding, request, tool):
    if tool == "latest":
        return binding.tools.latest(request.metric, binding.end, max_age_seconds=300)
    if tool == "window":
        start = utc((datetime.fromisoformat(binding.end) - timedelta(hours=request.hours)).isoformat())
        result = binding.tools.window(request.metric, start, binding.end, 300)
        if start < binding.start:
            # Outside the chosen slice is not evidence of a natural source gap.
            result.update(status="outside_development_slice", mean=None, min=None, max=None)
        return result
    raise ValueError("Tool not allowed")


def finish(request, binding, evidence, trace, error=None, select_evidence=None):
    reasons = []
    if error:
        reasons.append(error)
    for tool in TOOLS[request.intent]:
        if tool == "guidelines":
            if not evidence.get(tool):
                reasons.append("no_matching_guideline_evidence")
        elif evidence.get(tool, {}).get("status") != "available":
            reasons.append(evidence.get(tool, {}).get("status", "missing_tool_evidence"))
    if request.intent == "assessment":
        reasons.append("regulatory_or_safety_assessment_not_validated")
    # No free-form model text in Phase 3A. Optional injected selector is tested only
    # against evidence IDs; selection cannot add claims or override abstention.
    ids = []
    if "latest" in evidence and evidence["latest"]["status"] == "available":
        ids.append(f"telemetry:{binding.database_sha256}:{evidence['latest']['observation']['id']}")
    if "window" in evidence and evidence["window"]["status"] == "available":
        ids.extend(f"telemetry:{binding.database_sha256}:{i}" for i in evidence["window"]["evidence_ids"])
    ids.extend(d["id"] for d in evidence.get("guidelines", []))
    if select_evidence is not None and not reasons:
        try:
            selected = select_evidence(request, tuple(ids))
            if (not isinstance(selected, (list, tuple)) or any(type(i) is not str for i in selected)
                    or set(selected) != set(ids) or len(selected) != len(ids)):
                raise ValueError("Evidence ID mismatch")
        except Exception:
            reasons.append("invalid_evidence_selection")
    return {"mode": "offline_evidence_only", "request": asdict(request),
            "provenance": binding.provenance(), "tool_trace": trace,
            "evidence": evidence, "available_evidence_ids": ids,
            "abstained": bool(reasons), "reasons": list(dict.fromkeys(reasons)),
            "answer": None, "llm_model": None,
            "limitations": "Historical development replay; arithmetic sample summaries only; no live, compliance or safety verdict."}


class State(TypedDict, total=False):
    pending: list[str]
    evidence: dict
    trace: list[str]
    error: str
    result: dict


def build_graph(binding, request, retrieve, corpus, planner=default_plan, select_evidence=None):
    from langgraph.graph import END, START, StateGraph

    def plan_node(state):
        try:
            return {"pending": validate_plan(request, planner(request)), "evidence": {}, "trace": [], "error": ""}
        except Exception:
            return {"pending": [], "evidence": {}, "trace": [], "error": "invalid_tool_plan"}

    def route(state):
        return state["pending"][0] if state["pending"] else "finish"

    def node(tool):
        def invoke(state):
            trace = state["trace"] + [tool]
            try:
                value = (retrieve_guidelines(request, retrieve, corpus) if tool == "guidelines"
                         else telemetry(binding, request, tool))
                return {"pending": state["pending"][1:], "trace": trace,
                        "evidence": {**state["evidence"], tool: value}}
            except Exception:
                return {"pending": [], "trace": trace, "error": "tool_execution_failed"}
        return invoke

    def finish_node(state):
        return {"result": finish(request, binding, state["evidence"], state["trace"],
                                 state["error"], select_evidence)}

    graph = StateGraph(State)
    graph.add_node("plan", plan_node)
    graph.add_node("finish", finish_node)
    destinations = {name: name for name in ("latest", "window", "guidelines", "finish")}
    graph.add_edge(START, "plan")
    graph.add_conditional_edges("plan", route, destinations)
    for tool in ("latest", "window", "guidelines"):
        graph.add_node(tool, node(tool))
        graph.add_conditional_edges(tool, route, destinations)
    graph.add_edge("finish", END)
    return graph.compile()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--condition", choices=HASHES, required=True)
    parser.add_argument("--room", choices=ROOMS, required=True)
    parser.add_argument("--intent", choices=TOOLS, required=True)
    parser.add_argument("--metric", choices=UNITS, required=True)
    parser.add_argument("--hours", type=int, choices=(1, 8, 24), default=1)
    parser.add_argument("--authority", choices=("sl", "who"), default="sl")
    args = parser.parse_args()
    from backend.app.retrieval.seed import SEED, SmokeEmbeddings, build_store
    binding = bind_replay(args.condition, args.room)
    request = Request(args.intent, args.metric, args.hours, args.authority)
    corpus = {d["id"]: d for d in json.loads(SEED.read_text(encoding="utf-8"))}
    store = build_store(SmokeEmbeddings()) if "guidelines" in TOOLS[request.intent] else None
    retrieve = lambda query: store.similarity_search(query, k=2)
    output = build_graph(binding, request, retrieve, corpus).invoke({})["result"]
    output["embedding_mode"] = "token_hash_smoke_only" if store is not None else None
    print(json.dumps(output, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
