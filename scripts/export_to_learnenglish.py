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

    src_root = dist_root() / "miniprogram"
    dest_root = learnenglish_root() / "miniprogram"
    if not src_root.is_dir():
        print(f"nothing to export: {src_root} missing (run generate_assets first)", file=sys.stderr)
        return 1
    if not dest_root.is_dir():
        print(f"learnEnglish miniprogram missing: {dest_root}", file=sys.stderr)
        return 1

    copied = 0
    for path in src_root.rglob("*"):
        if not path.is_file():
            continue
        rel = path.relative_to(src_root)
        parts = rel.parts
        is_cover = parts[:2] == ("assets", "images") and path.name.endswith("_cover.png")
        is_study = parts[:1] and parts[0].startswith("packageStudy") and (
            (len(parts) >= 3 and parts[1] == "assets" and parts[2] == "images")
            or (len(parts) >= 3 and parts[1] == "assets" and parts[2] == "audio")
        )
        if args.images_only and path.suffix.lower() != ".png":
            continue
        if not (is_cover or is_study):
            continue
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
