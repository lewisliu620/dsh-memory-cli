# docs/assets

Generated demo media for dsh-memory.

- `demo.svg` — vector terminal rendering of a real CLI run.
- `demo.png` — raster version of the same transcript.

Both are produced by `scripts/render_demo.py`, which executes the CLI against
a throwaway database and captures the real stdout. Regenerate with:

```bash
make assets
```

Do not hand-edit the SVG/PNG, and do not add placeholder image links. If the
CLI output changes, re-run the generator so the assets match the code.
