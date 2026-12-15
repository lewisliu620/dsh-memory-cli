import json
import os

from dsh_memory.cli import main

EXAMPLES = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "examples", "sessions")


def test_cli_remember_and_stats(tmp_path, capsys):
    db = str(tmp_path / "cli.db")
    rc = main(["--db", db, "remember", "--text", "CLI smoke note", "--project", "demo"])
    assert rc == 0
    capsys.readouterr()  # flush the non-JSON remember output
    rc = main(["--db", db, "stats", "--json"])
    assert rc == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["total"] == 1
    assert payload["projects"][0]["project"] == "demo"


def test_cli_import_search_context(tmp_path, capsys):
    db = str(tmp_path / "cli.db")
    rc = main(["--db", db, "import", EXAMPLES, "--json"])
    assert rc == 0
    imported = json.loads(capsys.readouterr().out)
    assert imported["imported"] == 9

    rc = main(["--db", db, "search", "kitchenware", "--json"])
    assert rc == 0
    hits = json.loads(capsys.readouterr().out)
    assert hits and "kitchenware" in hits[0]["content"]

    rc = main(["--db", db, "context", "pricing rule", "--max-tokens", "150"])
    assert rc == 0
    out = capsys.readouterr().out
    assert out.startswith("# Recalled memory for: pricing rule")
    assert "Estimated ~" in out


def test_cli_dsh_import_unverified_flag(tmp_path, capsys):
    db = str(tmp_path / "cli.db")
    # Point discovery at an empty temp dir so nothing is imported.
    os.environ["DSH_SESSION_ROOT"] = str(tmp_path / "nope")
    rc = main(["--db", db, "dsh-import"])
    assert rc == 0
    out = capsys.readouterr().out
    assert "not yet verified" in out
    os.environ.pop("DSH_SESSION_ROOT", None)
