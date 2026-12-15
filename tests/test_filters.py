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


def test_project_filter(tmp_path):
    store = MemoryStore(str(tmp_path / "mem.db"))
    _load(store)
    hits = search(store, "", project="content-workflow")
    assert hits
    assert all(r.project == "content-workflow" for r in hits)
    assert len(hits) == 4  # all beta messages inherit the document project
    store.close()


def test_since_filter(tmp_path):
    store = MemoryStore(str(tmp_path / "mem.db"))
    _load(store)
    hits = search(store, "", since="2026-12-01")
    # Alpha records on 2026-11-28 must be excluded.
    assert all(r.ts >= "2026-12-01" for r in hits)
    assert not any("kitchenware" in r.content for r in hits)
    store.close()


def test_until_filter(tmp_path):
    store = MemoryStore(str(tmp_path / "mem.db"))
    _load(store)
    hits = search(store, "", until="2026-12-04")
    assert all(r.ts <= "2026-12-04T23:59:59" for r in hits)
    assert not any("newsletter" in r.content for r in hits)
    store.close()


def test_project_and_window_combined(tmp_path):
    store = MemoryStore(str(tmp_path / "mem.db"))
    _load(store)
    hits = search(store, "", project="content-workflow", since="2026-12-06")
    assert len(hits) == 2  # 12-06 reuse note + 12-08 voiceover note
    store.close()
