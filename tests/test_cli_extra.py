import json

from dsh_memory.cli import main


def test_cli_remember_positional_words(tmp_path, capsys):
    db = str(tmp_path / "cli.db")
    rc = main(["--db", db, "remember", "positional", "note", "text", "--project", "demo"])
    assert rc == 0
    capsys.readouterr()
    main(["--db", db, "stats", "--json"])
    payload = json.loads(capsys.readouterr().out)
    assert payload["total"] == 1


def test_cli_context_json_payload(tmp_path, capsys):
    db = str(tmp_path / "cli.db")
    main(["--db", db, "remember", "first context note about pricing", "--project", "p"])
    main(["--db", db, "remember", "second unrelated note", "--project", "q"])
    capsys.readouterr()
    rc = main(["--db", db, "context", "pricing", "--json"])
    assert rc == 0
    payload = json.loads(capsys.readouterr().out)
    assert set(payload) >= {"query", "records", "estimated_tokens", "omitted", "text"}
    assert payload["records"]
    assert "pricing" in payload["records"][0]["content"]


def test_cli_search_no_match_human_message(tmp_path, capsys):
    db = str(tmp_path / "cli.db")
    main(["--db", db, "remember", "one note"])
    capsys.readouterr()
    rc = main(["--db", db, "search", "definitely-not-present-xyz"])
    assert rc == 0
    assert "(no matches)" in capsys.readouterr().out


def test_cli_duplicate_remember_is_skipped(tmp_path, capsys):
    db = str(tmp_path / "cli.db")
    main(["--db", db, "remember", "dup note", "--project", "p"])
    rc = main(["--db", db, "remember", "dup note", "--project", "p"])
    assert rc == 0
    out = capsys.readouterr().out
    assert "duplicate" in out


def test_cli_stats_json_project_grouping(tmp_path, capsys):
    db = str(tmp_path / "cli.db")
    main(["--db", db, "remember", "a", "--project", "alpha"])
    main(["--db", db, "remember", "b", "--project", "alpha"])
    main(["--db", db, "remember", "c", "--project", "beta"])
    capsys.readouterr()
    main(["--db", db, "stats", "--json"])
    payload = json.loads(capsys.readouterr().out)
    assert payload["total"] == 3
    by = {p["project"]: p["count"] for p in payload["projects"]}
    assert by == {"alpha": 2, "beta": 1}
