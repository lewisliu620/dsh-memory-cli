import os

from dsh_memory.store import MemoryStore
from dsh_memory.importer import iter_path

EXAMPLES = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "examples", "sessions")


def _import(store: MemoryStore) -> dict[str, int]:
    imported = duplicates = empty = 0
    for _source, record in iter_path(EXAMPLES):
        added, reason = store.add_memory(
            role=record["role"],
            content=record["content"],
            project=record["project"],
            session_id=record["session_id"],
            seq=record["seq"],
            ts=record["ts"],
        )
        if added:
            imported += 1
        elif reason == "duplicate":
            duplicates += 1
        else:
            empty += 1
    return {"imported": imported, "duplicates": duplicates, "empty": empty}


def test_imports_example_fixtures(tmp_path):
    store = MemoryStore(str(tmp_path / "mem.db"))
    result = _import(store)
    # 5 JSONL events in alpha.jsonl + 4 messages in beta.json
    assert result["imported"] == 9
    assert result["duplicates"] == 0
    assert store.count() == 9
    store.close()


def test_role_and_project_mapping(tmp_path):
    store = MemoryStore(str(tmp_path / "mem.db"))
    _import(store)
    records = {r.content: r for r in store.all_records()}

    kitchen = next(r for r in records.values() if "kitchenware" in r.content)
    assert kitchen.role == "user"
    assert kitchen.project == "shopee-thai-store"
    assert kitchen.session_id == "sess-alpha"

    tool = next(r for r in records.values() if r.content.startswith("search_items"))
    assert tool.role == "tool"

    beta = next(r for r in records.values() if "newsletter draft" in r.content)
    assert beta.role == "user"
    # Document-level session.project propagates to records missing a project.
    assert beta.project == "content-workflow"
    assert beta.session_id == "sess-beta"
    store.close()
