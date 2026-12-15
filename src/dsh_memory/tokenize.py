"""Token estimation.

This is a *heuristic estimate*, not a real model tokenizer. There is no
vocabulary file and no network call. The estimate is intentionally simple so
the CLI can stay zero-dependency; callers must label any number derived from
it as an estimate.
"""

from __future__ import annotations

import re

_CJK_RE = re.compile(
    r"[\u4e00-\u9fff\u3040-\u30ff\uac00-\ud7af\u3400-\u4dbf]"
)


def estimate_tokens(text: str) -> int:
    """Rough token count.

    Rule of thumb used here:
    - each CJK character ≈ 1 token;
    - remaining Latin/digit/script characters ≈ 1 token per 4 characters.

    Empty / whitespace-only input returns 0.
    """
    if not text or not text.strip():
        return 0
    cjk = len(_CJK_RE.findall(text))
    other = len(text) - cjk
    return cjk + (other // 4)
