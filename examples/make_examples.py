#!/usr/bin/env python3
"""Regenerate the example session fixtures under ``examples/sessions/``.

Run from the repository root::

    python3 examples/make_examples.py
"""

from __future__ import annotations

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SESSIONS_DIR = os.path.join(HERE, "sessions")

ALPHA_LINES = [
    {
        "type": "user/message",
        "seq": 1,
        "time": "2026-11-28T09:15:00Z",
        "session": "sess-alpha",
        "cwd": "shopee-thai-store",
        "data": {"content": "We decided to keep the Thai shop category kitchenware only."},
    },
    {
        "type": "assistant/message",
        "seq": 2,
        "time": "2026-11-28T09:16:00Z",
        "session": "sess-alpha",
        "cwd": "shopee-thai-store",
        "data": {"content": "Noted: Thai store is kitchen and home goods; no electronics listing."},
    },
    {
        "type": "tool/call",
        "seq": 3,
        "time": "2026-11-28T09:20:00Z",
        "session": "sess-alpha",
        "cwd": "shopee-thai-store",
        "data": {"name": "search_items", "arguments": "query=stainless+steel+spatula"},
    },
    {
        "type": "user/message",
        "seq": 4,
        "time": "2026-12-02T14:05:00Z",
        "session": "sess-alpha",
        "cwd": "shopee-thai-store",
        "data": {"content": "Pricing rule: compare against the three cheapest competitors before listing."},
    },
    {
        "type": "assistant/message",
        "seq": 5,
        "time": "2026-12-02T14:07:00Z",
        "session": "sess-alpha",
        "cwd": "shopee-thai-store",
        "data": {"content": "Dedup check on imports: identical repeated lines should be stored once."},
    },
]

BETA_DOC = {
    "session": {"id": "sess-beta", "project": "content-workflow"},
    "messages": [
        {"role": "user", "content": "The newsletter draft must not include WeChat IDs or prices.", "timestamp": "2026-12-05T10:00:00Z", "session_id": "sess-beta"},
        {"role": "assistant", "content": "Agreed: the body stays referral-free; CTA uses comment-section hooks only.", "timestamp": "2026-12-05T10:02:00Z", "session_id": "sess-beta"},
        {"role": "user", "content": "Reused existing cover assets instead of generating new images for the kids-story account.", "timestamp": "2026-12-06T19:30:00Z", "session_id": "sess-beta"},
        {"role": "note", "content": "Voiceover uses the Lewis sample at 280-300 words per minute, no broadcast tone.", "timestamp": "2026-12-08T08:40:00Z", "session_id": "sess-beta", "project": "content-workflow"},
    ],
}


def main() -> None:
    os.makedirs(SESSIONS_DIR, exist_ok=True)
    alpha_path = os.path.join(SESSIONS_DIR, "alpha.jsonl")
    with open(alpha_path, "w", encoding="utf-8") as fh:
        for line in ALPHA_LINES:
            fh.write(json.dumps(line, ensure_ascii=False) + "\n")

    beta_path = os.path.join(SESSIONS_DIR, "beta.json")
    with open(beta_path, "w", encoding="utf-8") as fh:
        json.dump(BETA_DOC, fh, ensure_ascii=False, indent=2)
        fh.write("\n")

    print(f"wrote {alpha_path}")
    print(f"wrote {beta_path}")


if __name__ == "__main__":
    main()
