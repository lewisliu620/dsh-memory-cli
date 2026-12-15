from dsh_memory.store import MemoryStore
from dsh_memory.importer import iter_path
import os

EXAMPLES = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "examples", "sessions")


def _load(store: MemoryStore) -> int:
    imported = 0
    for _source, record in iter_path(EXAMPLES):
        added, _ = store.add_memory(
            role=record["role"],
            content=record["content"],
            project=record["project"],
            session_id=record["session_id"],
            seq=record["seq"],
            ts=record["ts"],
        )
        imported += int(added)
    return imported


def test_duplicate_content_is_skipped(tmp_path):
    store = MemoryStore(str(tmp_path / "mem.db"))
    added1, reason1 = store.add_memory(content="same note", role="user", project="p", ts="2026-12-01T00:00:00Z")
    added2, reason2 = store.add_memory(content="same note", role="user", project="p", ts="2026-12-01T00:00:00Z")
    assert added1 is True and reason1 == "inserted"
    assert added2 is False and reason2 == "duplicate"
    assert store.count() == 1
    store.close()


def test_reimporting_directory_yields_duplicates(tmp_path):
    store = MemoryStore(str(tmp_path / "mem.db"))
    first = _load(store)
    assert first == 9

    duplicates = 0
    for _source, record in iter_path(EXAMPLES):
        added, reason = store.add_memory(
            role=record["role"],
            content=record["content"],
            project=record["project"],
            session_id=record["session_id"],
            seq=record["seq"],
            ts=record["ts"],
        )
        if reason == "duplicate":
            duplicates += 1
    assert duplicates == 9
    assert store.count() == 9
    store.close()


def test_empty_content_is_rejected(tmp_path):
    store = MemoryStore(str(tmp_path / "mem.db"))
    added, reason = store.add_memory(content="   ")
    assert added is False and reason == "empty"
    store.close()
