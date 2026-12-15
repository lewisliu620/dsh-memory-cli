from dsh_memory.store import MemoryStore
from dsh_memory.search import search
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


def test_full_text_match(tmp_path):
    store = MemoryStore(str(tmp_path / "mem.db"))
    _load(store)
    hits = search(store, "kitchenware")
    assert hits, "expected at least one match for 'kitchenware'"
    assert any("kitchenware" in r.content for r in hits)
    store.close()


def test_substring_fallback_for_unmatched_tokens(tmp_path):
    store = MemoryStore(str(tmp_path / "mem.db"))
    _load(store)
    # FTS5 may not tokenize this loosely; fallback LIKE should still find it.
    hits = search(store, "competitors")
    assert hits and any("competitors" in r.content for r in hits)
    store.close()


def test_no_match_returns_empty(tmp_path):
    store = MemoryStore(str(tmp_path / "mem.db"))
    _load(store)
    assert search(store, "zzzqxv-nonexistent-term") == []
    store.close()
