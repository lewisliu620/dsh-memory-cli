"""dsh-memory: decoupled local cross-session memory for coding agents.

Zero-dependency Python standard library implementation. The core store is
intentionally host-agnostic: it ingests generic JSON / JSONL session exports
and exposes CLI + (optional) MCP/HTTP entry points. The DeepSeek Harness
(DSH) adapter layer is a thin, best-effort shim kept separate from the core
and is explicitly marked "not yet verified against a real DSH runtime".
"""

__version__ = "0.1.0"
