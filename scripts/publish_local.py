#!/usr/bin/env python3
"""Atomically publish dist/env/<id>.json to the T3 Code environment themes dir.

  python -I -X utf8 scripts/publish_local.py --theme antigravity [--set] [--dry-run]
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DIR = Path.home() / ".t3" / "userdata" / "themes"

# Isolated script execution excludes the scripts directory from sys.path.
if __name__ == "__main__":
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import validate_theme_id


def is_color_map(value) -> bool:
    return isinstance(value, dict) and all(
        isinstance(color, str) and color.strip() for color in value.values()
    )


def validate_environment_theme(data) -> str | None:
    if not isinstance(data, dict):
        return "environment theme must be a JSON object"
    fields = ("name", "appearance", "colors", "variants", "css")
    missing = [field for field in fields if field not in data]
    if missing:
        return f"environment theme is missing {', '.join(missing)}"
    if not isinstance(data["name"], str) or not data["name"].strip():
        return "name must be a non-empty string"
    if data["appearance"] not in ("dark", "light"):
        return "appearance must be 'dark' or 'light'"
    if not is_color_map(data["colors"]):
        return "colors must be an object of color strings"
    if not isinstance(data["variants"], dict) or not all(
        mode in ("dark", "light") and is_color_map(colors)
        for mode, colors in data["variants"].items()
    ):
        return "variants must map appearances to objects of color strings"
    if not isinstance(data["css"], str):
        return "css must be a string"
    return None


def publish(dest: Path, payload: bytes) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(prefix=f".{dest.stem}.", suffix=".tmp", dir=dest.parent)
    tmp = Path(name)
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(payload)
            fh.flush()
            os.fsync(fh.fileno())
        for attempt in range(5):
            try:
                os.replace(tmp, dest)
                break
            except PermissionError:
                if attempt == 4:
                    raise
                time.sleep(0.12)
    finally:
        tmp.unlink(missing_ok=True)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--theme", required=True, help="theme id (dist/env/<id>.json)")
    ap.add_argument("--set", action="store_true", help="run `t3 theme set <id>` after publishing")
    ap.add_argument("--themes-dir", type=Path, default=DEFAULT_DIR)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    id_error = validate_theme_id(args.theme)
    if id_error:
        print(f"error: {id_error}", file=sys.stderr)
        return 1
    if args.set and args.themes_dir.resolve() != DEFAULT_DIR.resolve():
        print("error: --set cannot be combined with a custom --themes-dir (t3 theme set targets the default state dir)",
              file=sys.stderr)
        return 1

    src = ROOT / "dist" / "env" / f"{args.theme}.json"
    try:
        payload = src.read_bytes()
    except FileNotFoundError:
        print(f"error: {src} not found; run scripts/build.py first", file=sys.stderr)
        return 1
    except OSError as exc:
        print(f"error: cannot read {src.name}: {exc}", file=sys.stderr)
        return 1
    try:
        data = json.loads(payload.decode("utf-8"))
    except (UnicodeError, json.JSONDecodeError) as exc:
        print(f"error: {src.name} is invalid JSON: {exc}", file=sys.stderr)
        return 1
    shape_error = validate_environment_theme(data)
    if shape_error:
        print(f"error: {src.name}: {shape_error}", file=sys.stderr)
        return 1

    dest = args.themes_dir / f"{args.theme}.json"
    if args.dry_run:
        print(f"[dry-run] would publish {src} -> {dest}" + (" and run t3 theme set" if args.set else ""))
        return 0

    try:
        publish(dest, payload)
    except OSError as exc:
        print(f"error: cannot publish {dest.name}: {exc}", file=sys.stderr)
        return 1
    print(f"published {dest}")

    if args.set:
        exe = shutil.which("t3")
        if not exe:
            print("error: `t3` not found on PATH; set the theme in the T3 UI", file=sys.stderr)
            return 1
        try:
            return subprocess.call([exe, "theme", "set", args.theme])
        except OSError as exc:
            print(f"error: theme was published to {dest}, but failed to launch `{exe}`: {exc}",
                  file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
