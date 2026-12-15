#!/usr/bin/env python3
"""Regenerate the terminal demo assets from real CLI output.

This script executes the dsh-memory CLI against a throwaway database in a
temporary directory, captures the actual stdout, and renders:

- ``docs/assets/demo.svg``
- ``docs/assets/demo.png``

No transcript text is hard-coded: every line in the images comes from a real
CLI run. Re-run after changing CLI output::

    python3 scripts/render_demo.py

Dependencies: Pillow (already in the dev environment). No asciinema/agg,
no Rust toolchain is used.
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "docs" / "assets"

# Palette (education color card, dark terminal background).
BG = "#0f172a"
BAR = "#1e293b"
DOT_RED = "#FF6B6B"
DOT_YELLOW = "#fbbf24"
DOT_GREEN = "#7ED321"
COLORS = {
    "comment": "#4A90E2",
    "prompt": "#7ED321",
    "command": "#f1f5f9",
    "output": "#cbd5e1",
    "footer": "#94a3b8",
}

FONT_REGULAR = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"

COMMANDS = [
    (
        "import examples/sessions",
        ["-m", "dsh_memory", "import", str(ROOT / "examples" / "sessions")],
    ),
    ("search kitchenware", ["-m", "dsh_memory", "search", "kitchenware"]),
    (
        'context "pricing rule" --max-tokens 120',
        ["-m", "dsh_memory", "context", "pricing rule", "--max-tokens", "120"],
    ),
    (
        'remember "Manual note: prefer zero-dependency stdlib tools" --project demo',
        [
            "-m",
            "dsh_memory",
            "remember",
            "Manual note: prefer zero-dependency stdlib tools",
            "--project",
            "demo",
        ],
    ),
    ("stats", ["-m", "dsh_memory", "stats"]),
]


def run_command(argv: list[str], env: dict[str, str]) -> str:
    proc = subprocess.run(
        [sys.executable, *argv],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        check=True,
    )
    return proc.stdout


def build_transcript() -> list[tuple[str, str]]:
    """Execute the demo flow on a temp DB and return colored transcript lines."""
    transcript: list[tuple[str, str]] = [
        ("comment", "# dsh-memory v0.1.0 — real CLI output against a temporary database"),
        ("comment", "# adapter note: DSH integration is not yet verified on a real DSH runtime"),
    ]

    with tempfile.TemporaryDirectory(prefix="dsh-memory-demo-") as tmp:
        env = dict(os.environ)
        env["PYTHONPATH"] = str(ROOT / "src") + os.pathsep + env.get("PYTHONPATH", "")
        env["DSH_MEMORY_DB"] = str(Path(tmp) / "demo.db")

        for display, argv in COMMANDS:
            transcript.append(("prompt", f"$ python3 {display}"))
            stdout = run_command(argv, env)
            for line in stdout.splitlines():
                transcript.append(("output", line))
            transcript.append(("output", ""))

    transcript.append(("footer", "# temporary database removed after the run; nothing persisted in the repo"))
    return transcript


def _escape_xml(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )


def render_svg(transcript: list[tuple[str, str]], path: Path) -> None:
    font_size = 14
    line_height = 22
    pad_x = 24
    bar_height = 38
    char_width = font_size * 0.6
    max_len = max((len(text) for _, text in transcript), default=1)
    width = int(max(max_len * char_width + pad_x * 2, 720))
    height = bar_height + len(transcript) * line_height + 18

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'font-family="DejaVu Sans Mono, Noto Sans Mono, monospace">',
        f'<rect width="{width}" height="{height}" fill="{BG}"/>',
        f'<rect width="{width}" height="{bar_height}" fill="{BAR}"/>',
        f'<circle cx="18" cy="{bar_height / 2}" r="6" fill="{DOT_RED}"/>',
        f'<circle cx="38" cy="{bar_height / 2}" r="6" fill="{DOT_YELLOW}"/>',
        f'<circle cx="58" cy="{bar_height / 2}" r="6" fill="{DOT_GREEN}"/>',
        f'<text x="{width - pad_x}" y="{bar_height / 2 + 5}" fill="#94a3b8" font-size="12" '
        f'text-anchor="end">dsh-memory — local demo</text>',
    ]

    y = bar_height + line_height - 6
    for kind, text in transcript:
        color = COLORS[kind]
        weight = ' font-weight="bold"' if kind == "prompt" else ""
        parts.append(
            f'<text x="{pad_x}" y="{y}" fill="{color}" font-size="{font_size}"{weight}>'
            f"{_escape_xml(text)}</text>"
        )
        y += line_height

    parts.append("</svg>")
    path.write_text("\n".join(parts), encoding="utf-8")


def render_png(transcript: list[tuple[str, str]], path: Path) -> None:
    from PIL import Image, ImageDraw, ImageFont

    font_size = 15
    line_height = 23
    pad_x = 24
    bar_height = 38

    regular = ImageFont.truetype(FONT_REGULAR, font_size)
    bold = ImageFont.truetype(FONT_BOLD, font_size)

    def measure(text: str, font: ImageFont.ImageFont) -> float:
        return font.getlength(text) if text else 0

    max_len_px = max(
        (measure(text, bold if kind == "prompt" else regular) for kind, text in transcript),
        default=100,
    )
    width = int(max(max_len_px + pad_x * 2, 720))
    height = bar_height + len(transcript) * line_height + 18

    image = Image.new("RGB", (width, height), BG)
    draw = ImageDraw.Draw(image)
    draw.rectangle([0, 0, width, bar_height], fill=BAR)
    r = 6
    for cx, color in ((18, DOT_RED), (38, DOT_YELLOW), (58, DOT_GREEN)):
        draw.ellipse([cx - r, bar_height / 2 - r, cx + r, bar_height / 2 + r], fill=color)
    draw.text((width - pad_x, bar_height / 2 - 6), "dsh-memory — local demo",
              fill="#94a3b8", font=regular, anchor="ra")

    y = bar_height + 6
    for kind, text in transcript:
        font = bold if kind == "prompt" else regular
        draw.text((pad_x, y), text, fill=COLORS[kind], font=font)
        y += line_height

    image.save(path, "PNG")


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    transcript = build_transcript()
    render_svg(transcript, ASSETS / "demo.svg")
    render_png(transcript, ASSETS / "demo.png")

    svg = ASSETS / "demo.svg"
    png = ASSETS / "demo.png"
    print(f"wrote {svg} ({svg.stat().st_size} bytes)")
    print(f"wrote {png} ({png.stat().st_size} bytes)")
    if svg.stat().st_size == 0 or png.stat().st_size == 0:
        raise SystemExit("rendered asset is empty — refusing to commit a placeholder")


if __name__ == "__main__":
    main()
