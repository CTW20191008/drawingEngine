#!/usr/bin/env python3
"""Copy generated dist/miniprogram/assets into learnEnglish."""

import argparse
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from asset_gen.paths import dist_root, learnenglish_root


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="List files that would be copied",
    )
    parser.add_argument(
        "--images-only",
        action="store_true",
        help="Only sync assets/images (skip audio)",
    )
    args = parser.parse_args()

    src_root = dist_root() / "miniprogram" / "assets"
    dest_root = learnenglish_root() / "miniprogram" / "assets"
    if not src_root.is_dir():
        print(f"nothing to export: {src_root} missing (run generate_assets first)", file=sys.stderr)
        return 1
    if not dest_root.parent.is_dir():
        print(f"learnEnglish assets parent missing: {dest_root.parent}", file=sys.stderr)
        return 1

    subdirs = ["images"] if args.images_only else ["images", "audio"]
    copied = 0
    for sub in subdirs:
        src = src_root / sub
        if not src.is_dir():
            continue
        dest = dest_root / sub
        for path in src.rglob("*"):
            if not path.is_file():
                continue
            rel = path.relative_to(src_root)
            target = dest_root / rel
            print(f"{rel}")
            if args.dry_run:
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, target)
            copied += 1
    if args.dry_run:
        print("dry-run only")
    else:
        print(f"copied {copied} files -> {dest_root}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
