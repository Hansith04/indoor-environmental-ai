"""Offline integration acceptance against the existing DEVELOPMENT replay; no API calls."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from backend.app.ai.phase3a import ROOMS, Request, bind_replay, build_graph
from backend.app.retrieval.seed import SEED, SmokeEmbeddings, build_store


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def main():
    corpus = {d["id"]: d for d in json.loads(SEED.read_text(encoding="utf-8"))}
    store = build_store(SmokeEmbeddings())
    def retrieve(q):
        return store.similarity_search(q, k=2)
    count = 0
    for room in ROOMS:
        def run(condition, request):
            nonlocal count
            binding = bind_replay(condition, room)
            out = build_graph(binding, request, retrieve, corpus).invoke({})["result"]
            require(out["answer"] is None and out["llm_model"] is None, "Unexpected generation")
            require(out["provenance"]["condition"] == condition, "Wrong condition")
            count += 1
            return out
        for metric in ("temperature", "humidity", "co2", "pm25", "pm10"):
            for intent in ("latest", "window"):
                request = Request(intent, metric)
                full, reduced = (run(c, request) for c in ("full", "reduced"))
                require(not full["abstained"], "Full evidence unavailable")
                f, r = full["evidence"][intent], reduced["evidence"][intent]
                key = "value" if intent == "latest" else "mean"
                if intent == "window":
                    require(f["valid_count"] == 12 and f["coverage"] == 1, "Incomplete full window")
                if metric in ("temperature", "humidity"):
                    require(not reduced["abstained"] and f[key] == r[key], "Shared evidence mismatch")
                else:
                    require(reduced["abstained"] and r[key] is None, "Mask leakage")
                    require(not reduced["available_evidence_ids"], "Withheld ID leakage")
        for condition in ("full", "reduced"):
            out = run(condition, Request("assessment", "pm25", 24))
            require(out["abstained"], "Unsupported assessment")
            require(out["evidence"]["window"]["mean"] is None, "Unsupported 24h mean")
            require(out["evidence"]["window"]["expected_count"] == 288, "Wrong averaging period")
            require(out["evidence"]["guidelines"][0]["id"] == "SL2022-T2-PM25", "Missing guideline")
    print(json.dumps({"phase":"3A", "mode":"offline_development_replay",
                      "graph_invocations":count, "rooms":list(ROOMS), "conditions":["full","reduced"],
                      "result":"PASS", "scientific_evaluation":False, "hosted_requests":0}, indent=2))


if __name__ == "__main__":
    main()
