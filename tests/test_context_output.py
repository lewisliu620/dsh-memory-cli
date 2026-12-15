from dsh_memory.store import MemoryStore
from dsh_memory.context import build_context
from dsh_memory.importer import iter_path
import os

EXAMPLES = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "examples", "sessions")


def _load(store: MemoryStore) -> None:
    for _source, record in iter_path(EXAMPLES):
        store.add_memory(
            role=record["role"],
            content=record["content"],
            project=record["project"],
            session_id=record["session_id"],
            seq=record["seq"],
            ts=record["ts"],
        )


def test_context_text_shape(tmp_path):
    store = MemoryStore(str(tmp_path / "mem.db"))
    _load(store)
    result = build_context(store, "voiceover tone", max_tokens=400)
    text = result.text
    assert text.startswith("# Recalled memory for: voiceover tone")
    assert "- [" in text
    assert "heuristic estimate" in text
    assert result.records
    store.close()


def test_context_json_payload(tmp_path):
    store = MemoryStore(str(tmp_path / "mem.db"))
    _load(store)
    result = build_context(store, "kitchenware", max_tokens=200)
    assert isinstance(result.estimated_tokens, int)
    assert isinstance(result.omitted, int)
    assert all("content" in r.__dict__ for r in result.records)
    store.close()


def test_context_empty_query_lists_recency(tmp_path):
    store = MemoryStore(str(tmp_path / "mem.db"))
    _load(store)
    result = build_context(store, "", max_tokens=300)
    assert "no query" in result.text
    store.close()
