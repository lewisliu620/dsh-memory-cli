#!/usr/bin/env bash
# End-to-end demo against a throwaway database. No repository file or `.db`
# is left behind; the temporary directory is removed on exit.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export PYTHONPATH="$ROOT/src${PYTHONPATH:+:$PYTHONPATH}"

WORKDIR="$(mktemp -d)"
trap 'rm -rf "$WORKDIR"' EXIT
export DSH_MEMORY_DB="$WORKDIR/demo.db"

echo "== dsh-memory demo (temporary DB: $DSH_MEMORY_DB) =="
echo

echo "\$ python3 -m dsh_memory import examples/sessions"
python3 -m dsh_memory import "$ROOT/examples/sessions"
echo

echo "\$ python3 -m dsh_memory search kitchenware"
python3 -m dsh_memory search kitchenware
echo

echo "\$ python3 -m dsh_memory context \"pricing rule\" --max-tokens 120"
python3 -m dsh_memory context "pricing rule" --max-tokens 120
echo

echo "\$ python3 -m dsh_memory remember \"Manual note: prefer zero-dependency stdlib tools\" --project demo"
python3 -m dsh_memory remember "Manual note: prefer zero-dependency stdlib tools" --project demo
echo

echo "\$ python3 -m dsh_memory stats"
python3 -m dsh_memory stats
echo

echo "== done; the temporary database was removed on exit =="
