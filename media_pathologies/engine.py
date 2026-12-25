"""Build fixtures with ffmpeg and check files against their sidecars with ffprobe."""

import hashlib
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

from . import __version__
from .recipes import RECIPES

SCHEMA = 1
# Bitexact, single-threaded output: same ffmpeg build in, same bytes out.
OUTPUT_FLAGS = ("-threads", "1", "-fflags", "+bitexact", "-flags:v", "+bitexact",
                "-flags:a", "+bitexact", "-map_metadata", "-1")
PROBE_ARGS = ("-v", "error", "-count_packets", "-show_format", "-show_streams", "-of", "json")


class MediaPathologiesError(Exception):
    """Something the user can fix: a missing binary, an unknown name, a file in the way."""


def find_tool(name, explicit=None):
    wanted = explicit or os.environ.get(name.upper()) or name
    found = shutil.which(wanted)
    if not found:
        raise MediaPathologiesError(
            f"{name} not found (looked for {wanted!r}). Install ffmpeg, pass --{name}, or set {name.upper()}.")
    return found


def _run(cmd):
    return subprocess.run([str(c) for c in cmd], stdin=subprocess.DEVNULL, capture_output=True,
                          text=True, errors="replace")


def ffmpeg_args(recipe, output):
    """Arguments after the ffmpeg binary."""
    return ["-hide_banner", "-loglevel", "error", "-nostdin", "-y",
            *recipe.args, *OUTPUT_FLAGS, str(output)]


def _tool_version(tool):
    first = _run([tool, "-version"]).stdout.splitlines()
    return first[0].split(" Copyright")[0] if first else "unknown"


def sidecar_path(media):
    return Path(f"{media}.json")


def _sidecar(recipe, data, version):
    return {
        "schema": SCHEMA,
        "name": recipe.name,
        "file": recipe.file,
        "summary": recipe.summary,
        "trap": recipe.trap,
        "opens": recipe.opens,
        "ffprobe_args": list(PROBE_ARGS),
        "expect": [c.as_dict() for c in recipe.checks],
        "generated": {
            "by": f"media-pathologies {__version__}",
            "ffmpeg": version,
            "ffmpeg_args": ffmpeg_args(recipe, recipe.file),
            "kept_fraction": recipe.keep,
            "bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
        },
    }


def generate(out_dir, names=None, *, ffmpeg=None, force=False):
    """Write the named fixtures (default: all) and their sidecars. Returns the media paths."""
    names = list(dict.fromkeys(names or RECIPES))
    unknown = [n for n in names if n not in RECIPES]
    if unknown:
        raise MediaPathologiesError(f"unknown fixture: {', '.join(unknown)}. Known: {', '.join(RECIPES)}")
    tool = find_tool("ffmpeg", ffmpeg)
    out = Path(out_dir)
    recipes = [RECIPES[n] for n in names]
    if not force:
        taken = [str(p) for r in recipes for p in (out / r.file, sidecar_path(out / r.file)) if p.exists()]
        if taken:
            raise MediaPathologiesError(f"already exists: {', '.join(taken)}. Use --force to overwrite.")
    try:
        out.mkdir(parents=True, exist_ok=True)
    except OSError as e:
        raise MediaPathologiesError(f"cannot create {out}: {e.strerror}") from e
    version = _tool_version(tool)
    written = []
    # Build beside the target, so a failed run never leaves a half-made fixture behind.
    with tempfile.TemporaryDirectory(prefix=".media-pathologies-", dir=out) as tmp:
        for recipe in recipes:
            built = Path(tmp) / recipe.file
            done = _run([tool, *ffmpeg_args(recipe, built)])
            if done.returncode != 0 or not built.is_file():
                raise MediaPathologiesError(f"ffmpeg could not build {recipe.name}:\n{done.stderr.strip()}")
            data = built.read_bytes()
            if recipe.keep is not None:
                data = data[:int(len(data) * recipe.keep)]
                built.write_bytes(data)
            side = sidecar_path(built)
            side.write_text(json.dumps(_sidecar(recipe, data, version), indent=2) + "\n", encoding="utf-8")
            target = out / recipe.file
            os.replace(built, target)
            os.replace(side, sidecar_path(target))
            written.append(target)
    return written


def probe(media, *, ffprobe=None):
    """Run ffprobe. Returns (opened, parsed JSON, stderr)."""
    done = _run([find_tool("ffprobe", ffprobe), *PROBE_ARGS, "-i", media])
    try:
        info = json.loads(done.stdout or "{}")
    except json.JSONDecodeError:
        info = {}
    return done.returncode == 0, info, done.stderr.strip()


def fact(info, path):
    """Look up "format.<key>", "<type>.count" or "<type>.<n>.<key>" in ffprobe JSON. None if absent.

    "<type>.<n>.rotation" reads the display matrix, wherever ffprobe put it.
    """
    head, _, rest = path.partition(".")
    if head == "format":
        return info.get("format", {}).get(rest)
    streams = [s for s in info.get("streams", []) if s.get("codec_type") == head]
    if rest == "count":
        return len(streams)
    index, _, key = rest.partition(".")
    if not index.isdigit() or not key:
        raise MediaPathologiesError(f"malformed fact name: {path!r}")
    if int(index) >= len(streams):
        return None
    stream = streams[int(index)]
    if key == "rotation":
        return next((d["rotation"] for d in stream.get("side_data_list", []) if "rotation" in d), None)
    return stream.get(key)


def holds(check, actual):
    """Does one sidecar check hold? ffprobe prints many numbers as strings, so compare as numbers."""
    op, value = check["op"], check["value"]
    if op == "eq" and (value is None or isinstance(value, str)):
        return actual == value
    try:
        number = float(actual)
    except (TypeError, ValueError):
        return False
    if op == "eq":
        return number == value
    if op == "approx":
        return abs(number - value) <= check["tol"]
    if op == "lt":
        return number < value
    raise MediaPathologiesError(f"unknown op in sidecar: {op!r}")


def verify(media, *, ffprobe=None):
    """Compare a media file with its sidecar. Returns a list of mismatches, empty when it matches."""
    side = sidecar_path(media)
    try:
        spec = json.loads(side.read_text(encoding="utf-8"))
        schema, opens, checks = spec["schema"], spec["opens"], spec["expect"]
    except (OSError, ValueError, KeyError, TypeError) as e:
        raise MediaPathologiesError(f"cannot read sidecar {side}: {e}") from e
    if schema != SCHEMA:
        raise MediaPathologiesError(f"{side}: schema {schema!r} is not supported (expected {SCHEMA})")
    if not Path(media).is_file():
        return ["file is missing"]
    opened, info, stderr = probe(media, ffprobe=ffprobe)
    if opened != opens:
        return ["ffprobe should refuse this file, but opened it" if opened else f"ffprobe failed: {stderr}"]
    problems = []
    for check in checks:
        actual = fact(info, check["fact"])
        if not holds(check, actual):
            tol = f" +/- {check['tol']}" if check["op"] == "approx" else ""
            problems.append(f"{check['fact']}: expected {check['op']} {check['value']!r}{tol}, got {actual!r}")
    return problems
