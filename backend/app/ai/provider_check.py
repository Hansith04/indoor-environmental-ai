"""Explicit, bounded NVIDIA embedding and Groq chat API acceptance check; no real telemetry or secrets printed."""
import argparse
import json
import math
import os
import sys
import time

import httpx
from langchain_core.embeddings import Embeddings

from backend.app.retrieval.seed import build_store

EMBED_BASE = "https://integrate.api.nvidia.com/v1"
CHAT_BASE = "https://api.groq.com/openai/v1"
LLM = "openai/gpt-oss-120b"
EMBED = "nvidia/nemotron-3.5-embed-1b"
DIM = 2048


class NvidiaEmbeddings(Embeddings):
    def __init__(self, client):
        self.client = client

    def _embed(self, texts, mode):
        if not texts:
            return []
        # Reject overlength input rather than silently truncate.
        payload = {"model": EMBED, "input": texts, "input_type": mode,
                   "encoding_format": "float", "truncate": "NONE", "dimensions": DIM}
        print(f"NVIDIA embeddings: {mode}", flush=True)
        response = self.client.post(EMBED_BASE + "/embeddings", json=payload)
        response.raise_for_status()
        rows = sorted(response.json()["data"], key=lambda row: row["index"])
        if [row["index"] for row in rows] != list(range(len(texts))):
            raise ValueError("Unexpected embedding indices/count")
        vectors = []
        for row in rows:
            vector = row["embedding"]
            if len(vector) != DIM or not all(math.isfinite(v) for v in vector):
                raise ValueError("Unexpected embedding dimension or nonfinite values")
            norm = math.sqrt(math.fsum(v*v for v in vector))
            if not norm or not math.isfinite(norm):
                raise ValueError("Invalid embedding norm")
            vectors.append([v/norm for v in vector])
        return vectors

    def embed_documents(self, texts):
        return self._embed(texts, "passage")

    def embed_query(self, text):
        return self._embed([text], "query")[0]


def chat(client, messages, tools, choice):
    payload = {"model": LLM, "messages": messages, "tools": tools, "tool_choice": choice,
               "temperature": 0, "reasoning_effort": "low", "max_completion_tokens": 1024, "stream": False}
    started = time.perf_counter()
    print(f"Groq chat: tool_choice={choice}", flush=True)
    response = client.post(CHAT_BASE + "/chat/completions", json=payload)
    response.raise_for_status()
    body = response.json()
    item = body["choices"][0]
    print(json.dumps({"stage": "chat", "provider": "groq", "requested_model": LLM,
                      "returned_model": body.get("model"), "finish_reason": item.get("finish_reason"),
                      "latency_seconds": round(time.perf_counter()-started, 3),
                      "usage": body.get("usage")}))
    return item["message"]


def check_embeddings(client):
    store = build_store(NvidiaEmbeddings(client))
    docs = store.similarity_search("What is the Sri Lankan office PM2.5 24-hour guideline?", k=2)
    ids = [d.metadata["id"] for d in docs]
    print(json.dumps({"stage": "semantic_retrieval", "embedding_model": EMBED,
                      "dimensions": DIM, "retrieved_ids": ids}))
    if "SL2022-T2-PM25" not in ids:
        raise ValueError("Expected source absent from top two")
    print("Embedding smoke gate: PASS")


def check_chat(client):
    tools = [{"type": "function", "function": {"name": "get_test_marker",
               "description": "Return a fixed harmless software test marker.",
               "parameters": {"type": "object", "properties": {}, "additionalProperties": False}}}]
    messages = [{"role": "system", "content": "Use the provided tool when requested. Do not guess its result."},
                {"role": "user", "content": "Call get_test_marker now to get the software test marker."}]
    first = chat(client, messages, tools, "auto")
    calls = first.get("tool_calls") or []
    if len(calls) != 1 or calls[0]["function"]["name"] != "get_test_marker":
        raise ValueError("Expected one allow-listed tool call")
    call = calls[0]
    if json.loads(call["function"]["arguments"]) != {} or not call.get("id"):
        raise ValueError("Unexpected tool arguments or missing tool ID")
    print("Tool call: PASS (get_test_marker, empty arguments)")
    messages += [{"role": "assistant", "content": first.get("content"), "tool_calls": calls},
                 {"role": "tool", "tool_call_id": call["id"], "name": "get_test_marker", "content": "ENV_AI_TEST_7391"}]
    final = chat(client, messages, tools, "none")
    if "ENV_AI_TEST_7391" not in (final.get("content") or "") or final.get("tool_calls"):
        raise ValueError("Tool-result roundtrip failed")
    print("Tool-result roundtrip: PASS")
    print("LLM smoke gate: PASS")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", choices=("embeddings", "llm", "all"), default="all")
    args = parser.parse_args()
    stages = [("NVIDIA_API_KEY", check_embeddings), ("GROQ_API_KEY", check_chat)]
    if args.stage != "all":
        stages = [stages[0] if args.stage == "embeddings" else stages[1]]
    if any(not os.getenv(key, "").strip() for key, _ in stages):
        print("Required API key not configured; no requests sent.", file=sys.stderr)
        return 1
    for key, check in stages:
        try:
            with httpx.Client(headers={"Authorization": "Bearer " + os.environ[key].strip(),
                                       "Accept": "application/json"}, timeout=60,
                              follow_redirects=False) as client:
                check(client)
        except httpx.HTTPStatusError as exc:
            print(f"{check.__name__}: Provider HTTP status: {exc.response.status_code}", file=sys.stderr)
            return 1
        except (httpx.RequestError, ValueError, KeyError, TypeError, IndexError) as exc:
            print(f"{check.__name__} failed: {type(exc).__name__}", file=sys.stderr)
            return 1
    print("Requested provider smoke gates: PASS (not research evaluation)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
