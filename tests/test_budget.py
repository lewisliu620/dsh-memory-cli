from dsh_memory.store import MemoryStore
from dsh_memory.context import build_context
from dsh_memory.tokenize import estimate_tokens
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


def test_token_estimate_is_nonnegative_and_rough(tmp_path):
    assert estimate_tokens("") == 0
    assert estimate_tokens("hello world") >= 1
    # CJK counts closer to 1 per character than Latin prose.
    assert estimate_tokens("中文测试") >= estimate_tokens("abcd")


def test_budget_truncates_and_reports_omitted(tmp_path):
    store = MemoryStore(str(tmp_path / "mem.db"))
    _load(store)
    # Broad query recalls every fixture; a tiny budget must drop most of them.
    result = build_context(store, "", max_tokens=12, limit=20)
    assert len(result.records) >= 1
    assert result.omitted >= 1
    # Selected content must stay within budget plus at most one over-long line.
    max_line = max(estimate_tokens(r.content) for r in result.records) if result.records else 0
    assert result.estimated_tokens <= 12 + max_line
    store.close()


def test_large_budget_keeps_all_matches(tmp_path):
    store = MemoryStore(str(tmp_path / "mem.db"))
    _load(store)
    result = build_context(store, "Thai", max_tokens=10_000, limit=20)
    assert result.omitted == 0
    assert result.records
    store.close()
