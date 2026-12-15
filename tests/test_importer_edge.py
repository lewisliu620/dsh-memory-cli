import json

from dsh_memory.importer import iter_file, extract_record


def _write(tmp_path, name, text):
    p = tmp_path / name
    p.write_text(text, encoding="utf-8")
    return str(p)


def test_events_wrapper(tmp_path):
    doc = {"session": {"id": "s1", "project": "proj"}, "events": [
        {"role": "user", "content": "event one", "timestamp": "2026-12-01T09:00:00Z"},
        {"role": "assistant", "content": "event two", "timestamp": "2026-12-01T09:01:00Z"},
    ]}
    path = _write(tmp_path, "events.json", json.dumps(doc))
    records = list(iter_file(path))
    assert len(records) == 2
    assert all(r["project"] == "proj" and r["session_id"] == "s1" for r in records)


def test_bare_top_level_list(tmp_path):
    doc = [
        {"role": "user", "content": "bare A"},
        {"role": "note", "content": "bare B"},
    ]
    path = _write(tmp_path, "list.json", json.dumps(doc))
    records = list(iter_file(path))
    assert [r["content"] for r in records] == ["bare A", "bare B"]


def test_malformed_jsonl_line_is_skipped(tmp_path):
    lines = [
        json.dumps({"role": "user", "content": "valid kept", "timestamp": "2026-12-01T00:00:00Z"}),
        "{not valid json",
        "",
        json.dumps({"role": "assistant", "content": "second kept"}),
    ]
    path = _write(tmp_path, "mixed.jsonl", "\n".join(lines))
    records = list(iter_file(path))
    assert [r["content"] for r in records] == ["valid kept", "second kept"]


def test_block_list_content_is_flattened(tmp_path):
    record = {
        "role": "user",
        "content": [
            {"type": "text", "text": "first block"},
            {"type": "text", "text": "second block"},
            "plain string block",
        ],
    }
    normalized = extract_record(record)
    assert normalized is not None
    assert normalized["content"] == "first block\nsecond block\nplain string block"


def test_tool_call_name_and_arguments(tmp_path):
    record = {"type": "tool/call", "seq": 7, "time": "2026-12-01T01:00:00Z",
              "data": {"name": "run_tests", "arguments": "pytest tests/"}}
    normalized = extract_record(record)
    assert normalized["role"] == "tool"
    assert normalized["seq"] == 7
    assert "run_tests" in normalized["content"]
    assert "pytest tests/" in normalized["content"]


def test_non_dict_list_items_skipped(tmp_path):
    doc = ["a string", 42, {"role": "user", "content": "only dict kept"}]
    path = _write(tmp_path, "mixed-list.json", json.dumps(doc))
    records = list(iter_file(path))
    assert len(records) == 1 and records[0]["content"] == "only dict kept"


def test_empty_file_yields_nothing(tmp_path):
    path = _write(tmp_path, "empty.jsonl", "   \n  \n")
    assert list(iter_file(path)) == []


def test_unknown_event_type_defaults_to_note():
    normalized = extract_record({"type": "weather/forecast", "data": {"content": "unmapped event"}})
    assert normalized is not None and normalized["role"] == "note"
