from dsh_memory.store import MemoryStore


def test_z_suffix_timestamp_normalized_to_utc(tmp_path):
    store = MemoryStore(str(tmp_path / "m.db"))
    store.add_memory(content="noon UTC", ts="2026-12-01T12:00:00Z")
    record = store.all_records()[0]
    assert record.ts.endswith("+00:00")
    assert record.ts.startswith("2026-12-01T12:00:00")
    store.close()


def test_remember_fields_persisted(tmp_path):
    store = MemoryStore(str(tmp_path / "m.db"))
    store.add_memory(
        content="full record",
        role="assistant",
        project="proj-x",
        session_id="sess-9",
        source_file="export.jsonl",
        seq=3,
        ts="2026-12-03T10:00:00+08:00",
    )
    r = store.all_records()[0]
    assert r.role == "assistant"
    assert r.project == "proj-x"
    assert r.session_id == "sess-9"
    assert r.source_file == "export.jsonl"
    assert r.seq == 3
    store.close()


def test_same_content_different_project_is_not_duplicate(tmp_path):
    store = MemoryStore(str(tmp_path / "m.db"))
    store.add_memory(content="shared idea", project="alpha")
    added, reason = store.add_memory(content="shared idea", project="beta")
    assert added is True and reason == "inserted"
    assert store.count() == 2
    store.close()


def test_empty_store_stats(tmp_path):
    store = MemoryStore(str(tmp_path / "m.db"))
    assert store.count() == 0
    row = store.conn.execute("SELECT MIN(ts) AS t FROM memories").fetchone()
    assert row["t"] is None
    store.close()


def test_invalid_timestamp_falls_back_without_crash(tmp_path):
    store = MemoryStore(str(tmp_path / "m.db"))
    store.add_memory(content="odd timestamp", ts="not-a-date")
    r = store.all_records()[0]
    # Unparseable input is preserved verbatim rather than raising.
    assert r.ts == "not-a-date"
    store.close()
