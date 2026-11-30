"""Small curated guideline corpus. Hash embeddings are a smoke-test double, not semantic retrieval."""
import hashlib
import json
import math
import re
from pathlib import Path

from chromadb.config import Settings
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings

ROOT = Path(__file__).resolve().parents[3]
SEED = ROOT / "knowledge_base" / "seed_guidelines.json"


class SmokeEmbeddings(Embeddings):
    """Deterministic token hashing; no model download or API request."""

    def embed_query(self, text: str) -> list[float]:
        vector = [0.0] * 512
        for token in re.findall(r"[a-z0-9.]+", text.casefold()):
            index = int.from_bytes(hashlib.sha256(token.encode()).digest()[:4], "big") % len(vector)
            vector[index] += 1
        norm = math.sqrt(sum(x * x for x in vector))
        return [x / norm for x in vector] if norm else vector

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [self.embed_query(text) for text in texts]


def build_store(embeddings: Embeddings):
    records = json.loads(SEED.read_text(encoding="utf-8"))
    documents = [
        Document(page_content=row["text"], metadata={key: row[key] for key in ("id", "title", "url", "locator")})
        for row in records
    ]
    # A fresh collection prevents repeated runs from accumulating duplicates.
    import uuid
    return Chroma.from_documents(
        documents=documents,
        embedding=embeddings,
        ids=[row["id"] for row in records],
        collection_name="guidelines-" + uuid.uuid4().hex,
        client_settings=Settings(anonymized_telemetry=False),
    )
