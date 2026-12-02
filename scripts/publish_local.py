#!/usr/bin/env python3
"""Atomically publish dist/env/<id>.json to the T3 Code environment themes dir.

  python -I -X utf8 scripts/publish_local.py --theme antigravity [--set] [--dry-run]
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DIR = Path.home() / ".t3" / "userdata" / "themes"
THEME_ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--theme", required=True, help="theme id (dist/env/<id>.json)")
    ap.add_argument("--set", action="store_true", help="run `t3 theme set <id>` after publishing")
    ap.add_argument("--themes-dir", type=Path, default=DEFAULT_DIR)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    if not THEME_ID_RE.fullmatch(args.theme):
        print(f"error: invalid theme id '{args.theme}' (expected kebab-case [a-z0-9-])", file=sys.stderr)
        return 1
    if args.set and args.themes_dir.resolve() != DEFAULT_DIR.resolve():
        print("error: --set cannot be combined with a custom --themes-dir (t3 theme set targets the default state dir)",
              file=sys.stderr)
        return 1

    src = ROOT / "dist" / "env" / f"{args.theme}.json"
    if not src.is_file():
        print(f"error: {src} not found; run scripts/build.py first", file=sys.stderr)
        return 1
    try:
        json.loads(src.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print(f"error: {src.name} is invalid JSON: {exc}", file=sys.stderr)
        return 1

    dest = args.themes_dir / f"{args.theme}.json"
    if args.dry_run:
        print(f"[dry-run] would publish {src} -> {dest}" + (" and run t3 theme set" if args.set else ""))
        return 0

    args.themes_dir.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=f".{args.theme}.", suffix=".tmp", dir=args.themes_dir)
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(src.read_bytes())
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
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise
    print(f"published {dest}")

    if args.set:
        exe = shutil.which("t3")
        if not exe:
            print("error: `t3` not found on PATH; set the theme in the T3 UI", file=sys.stderr)
            return 1
        return subprocess.call([exe, "theme", "set", args.theme])
    return 0


if __name__ == "__main__":
    sys.exit(main())
