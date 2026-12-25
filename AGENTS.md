# Notes for coding agents

- Run tests: `python3 -m unittest` (needs ffmpeg and ffprobe; set `FFMPEG` / `FFPROBE` if not on PATH). No network.
- `media_pathologies/recipes.py` is the fixture table. Most changes belong there and nowhere else.
- `media_pathologies/engine.py` builds, probes and compares. `cli.py` only parses arguments and prints.
- Python standard library only. Python 3.12+.
- Do not fill in expected facts by copying ffprobe output. Work out the value first, then check it.
- A new recipe needs at least one `defect=True` fact that `clean.mp4` fails. Tests enforce this.
- Every `trap` sentence is a claim. Run it before writing it, and add it to `TrapTest` if it can be automated.
- Do not commit generated media.
- When the recipe list changes, update the `list` output and the file count in README.md.
- Changing the sidecar shape means raising `SCHEMA` in `engine.py`.
