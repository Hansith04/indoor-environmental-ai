"""Opt-in hosted development integration, retaining the Phase 3A evidence gate."""
import argparse
import json
import os
import sys
import time
from dataclasses import asdict

import httpx

from backend.app.ai.phase3a import (
    HASHES, ROOMS, TOOLS, Request, bind_replay, build_graph, validate_plan,
)
from backend.app.ai.provider_check import CHAT_BASE, EMBED_BASE, EMBED, LLM, NvidiaEmbeddings
from backend.app.retrieval.seed import SEED, build_store
from backend.app.telemetry.store import UNITS


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON key")
        result[key] = value
    return result


class AuditedClient:
    """Fixed provider endpoint and maximum two attempted calls; no retries."""
    def __init__(self, client, provider, audit):
        self.client, self.provider, self.audit = client, provider, audit
        self.count = 0

    def post(self, url, *, json):
        endpoint, model = ((EMBED_BASE + "/embeddings", EMBED)
                           if self.provider == "nvidia" else
                           (CHAT_BASE + "/chat/completions", LLM))
        if url != endpoint or json.get("model") != model or self.count >= 2:
            raise ValueError("Provider boundary exceeded")
        self.count += 1
        stage = (json["input_type"] if self.provider == "nvidia" else
                 json["tools"][0]["function"]["name"])
        event = dict(provider=self.provider, requested_model=model, stage=stage,
                     returned_model=None, usage=None, status="failed")
        self.audit.append(event)
        start = time.perf_counter()
        try:
            response = self.client.post(url, json=json)
            event["http_status"] = response.status_code
            response.raise_for_status()
            body = response.json()
            event["returned_model"] = body.get("model")
            event["usage"] = body.get("usage")
            if (event["returned_model"] not in (None, model)
                    or (self.provider == "groq" and event["returned_model"] != model)):
                raise ValueError("Unexpected returned model")
            event["status"] = "http_response_received"
            return response
        except Exception as exc:
            event["failure_type"] = type(exc).__name__
            raise
        finally:
            event["latency_seconds"] = round(time.perf_counter() - start, 6)


def function_result(client, name, properties, instructions, data):
    """Read exactly one inert local tool proposal; never execute model code."""
    tool = {"type": "function", "function": {"name": name,
        "description": instructions, "parameters": {"type": "object",
        "properties": properties, "required": list(properties), "additionalProperties": False}}}
    response = client.post(CHAT_BASE + "/chat/completions", json={
        "model": LLM, "messages": [{"role": "system", "content": instructions},
        {"role": "user", "content": json.dumps(data, ensure_ascii=False)}],
        "tools": [tool], "tool_choice": "required", "temperature": 0,
        "reasoning_effort": "low", "max_completion_tokens": 1024, "stream": False})
    choices = response.json()["choices"]
    if len(choices) != 1 or choices[0]["finish_reason"] != "tool_calls":
        raise ValueError("Incomplete tool response")
    message = choices[0]["message"]
    calls = message.get("tool_calls")
    if (not isinstance(calls, list) or len(calls) != 1
            or (message.get("content") or "").strip()):
        raise ValueError("Unexpected response content")
    call = calls[0]
    if (call.get("type") != "function" or not isinstance(call.get("id"), str)
            or not call["id"] or call["function"]["name"] != name):
        raise ValueError("Unexpected function")
    args = json.loads(call["function"]["arguments"], object_pairs_hook=unique_object)
    if not isinstance(args, dict) or set(args) != set(properties):
        raise ValueError("Unexpected arguments")
    return args


def planner(client, request):
    args = function_result(client, "select_tools", {
        "tools": {"type": "array", "items": {"type": "string",
                  "enum": ["latest", "window", "guidelines"]},
                  "minItems": 1, "maxItems": 2, "uniqueItems": True}},
        "Select exact required read-only tools in execution order. latest needs latest; "
        "window needs window; guideline needs guidelines; assessment needs window and guidelines. "
        "Do not supply other arguments.", asdict(request))
    return validate_plan(request, args["tools"])


def permitted_answer(result):
    """Canonical evidence statement, not unrestricted synthesis or entailment."""
    intent, evidence = result["request"]["intent"], result["evidence"]
    if intent == "guideline":
        doc, = evidence["guidelines"]
        return doc["text"] + " [" + doc["id"] + "]. Applicability is not established."
    if intent == "latest":
        e = evidence["latest"]
        return (f"{e['stream']['kind']} observation, {e['metric']}: {e['value']} {e['unit']} "
                f"at {e['observation']['observed_at']} (UTC). Not a live safety assessment.")
    if intent == "window":
        e = evidence["window"]
        return (f"{e['stream']['kind']} arithmetic sample summary for {e['metric']} "
                f"over ({e['start']}, {e['end']}] UTC: mean {e['mean']} {e['unit']}; "
                f"minimum {e['min']}; maximum {e['max']}; {e['valid_count']} samples. "
                "Not a compliance or exposure verdict.")
    raise ValueError("No permitted assessment answer")


def generate(client, result):
    allowed, ids = permitted_answer(result), result["available_evidence_ids"]
    proposal = function_result(client, "submit_answer", {
        "answer": {"type": "string"},
        "evidence_ids": {"type": "array", "items": {"type": "string"}}},
        "Submit the supplied supported answer verbatim and all supplied evidence IDs. "
        "Do not add, change, paraphrase or infer claims. No safety verdict.",
        {"answer": allowed, "evidence_ids": ids})
    cited = proposal["evidence_ids"]
    if (proposal["answer"] != allowed or not isinstance(cited, list)
            or any(type(x) is not str for x in cited)
            or len(cited) != len(ids) or set(cited) != set(ids)):
        raise ValueError("Unsupported answer or citations")
    return proposal["answer"], cited


def run_phase3b(binding, request, nvidia_client, groq_client):
    """Trusted binding only; no live/private telemetry or raw source data."""
    if binding.tools.stream.kind not in ("replay", "synthetic"):
        raise ValueError("Only development replay or synthetic fixtures permitted")
    audit = []
    nv = AuditedClient(nvidia_client, "nvidia", audit)
    gr = AuditedClient(groq_client, "groq", audit)
    corpus = {d["id"]: d for d in json.loads(SEED.read_text(encoding="utf-8"))}
    store = None

    def retrieve(query):
        nonlocal store
        if store is None:
            store = build_store(NvidiaEmbeddings(nv))
        return store.similarity_search(query, k=2)

    result = build_graph(binding, request, retrieve, corpus,
                         planner=lambda r: planner(gr, r)).invoke({})["result"]
    result.update(mode="bounded_hosted_development", embedding_model=None,
                  cited_evidence_ids=[], provider_audit=audit, scientific_evaluation=False)
    if not result["abstained"]:
        try:
            result["answer"], result["cited_evidence_ids"] = generate(gr, result)
            result["llm_model"] = LLM
        except Exception:
            result.update(answer=None, llm_model=None, cited_evidence_ids=[], abstained=True)
            result["reasons"].append("invalid_or_failed_generation")
    if nv.count:
        result["embedding_model"] = EMBED
    result["provider_attempts"] = len(audit)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--confirm-free-tier", action="store_true")
    parser.add_argument("--condition", choices=HASHES, required=True)
    parser.add_argument("--room", choices=ROOMS, required=True)
    parser.add_argument("--intent", choices=TOOLS, required=True)
    parser.add_argument("--metric", choices=UNITS, required=True)
    parser.add_argument("--hours", type=int, choices=(1, 8, 24), default=1)
    parser.add_argument("--authority", choices=("sl", "who"), default="sl")
    args = parser.parse_args()
    keys = [os.getenv(k, "").strip() for k in ("NVIDIA_API_KEY", "GROQ_API_KEY")]
    if not args.confirm_free_tier or not all(keys):
        print("Free-tier confirmation and both scoped keys required; no requests sent.", file=sys.stderr)
        return 1
    binding = bind_replay(args.condition, args.room)
    request = Request(args.intent, args.metric, args.hours, args.authority)
    with httpx.Client(headers={"Authorization": "Bearer " + keys[0]}, timeout=60,
                      follow_redirects=False, trust_env=False) as nv, \
         httpx.Client(headers={"Authorization": "Bearer " + keys[1]}, timeout=60,
                      follow_redirects=False, trust_env=False) as gr:
        result = run_phase3b(binding, request, nv, gr)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return int(any(r in result["reasons"] for r in
        ("invalid_tool_plan", "tool_execution_failed", "invalid_or_failed_generation")))


if __name__ == "__main__":
    sys.exit(main())
