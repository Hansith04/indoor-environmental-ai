"""Credential-free infrastructure checks, not research evaluation."""
import pytest

from backend.app.ai.phase1 import Answer, build_graph
from backend.app.retrieval.seed import SmokeEmbeddings, build_store


@pytest.fixture(scope="module")
def store():
    return build_store(SmokeEmbeddings())


def test_retrieval_has_expected_source(store):
    docs = store.similarity_search("Sri Lankan offices public places PM2.5 50", k=2)
    assert "SL2022-T2-PM25" in {doc.metadata["id"] for doc in docs}
    assert all(doc.metadata["url"] and doc.metadata["locator"] for doc in docs)


def test_evidence_only_graph(store):
    graph = build_graph(lambda q: store.similarity_search(q, k=2))
    state = graph.invoke({"question": "WHO annual PM10"})
    assert state["result"]["mode"] == "evidence_only"
    assert state["result"]["answer"] is None
    assert state["evidence"]


def test_empty_retrieval_does_not_call_generator():
    def unexpected(*args):
        pytest.fail("Generation must not run without retrieved evidence")
    state = build_graph(lambda q: [], unexpected).invoke({"question": "missing"})
    assert state["result"]["answer"] is None


def test_unknown_citation_is_rejected(store):
    graph = build_graph(lambda q: store.similarity_search(q, k=2),
                        lambda q, evidence: Answer(answer="Test double", source_ids=["invented"], abstained=False))
    result = graph.invoke({"question": "PM2.5"})["result"]
    assert result["abstained"] is True
    assert result["source_ids"] == []
