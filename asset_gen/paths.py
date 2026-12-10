"""Resolve learnEnglish catalog root and local dist output."""

from __future__ import annotations

import os
from pathlib import Path

ENGINE_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_LEARN_ENGLISH_ROOT = ENGINE_ROOT.parent / "learnEnglish"


def learnenglish_root() -> Path:
    raw = os.environ.get("LEARN_ENGLISH_ROOT")
    if raw:
        return Path(raw).expanduser().resolve()
    return DEFAULT_LEARN_ENGLISH_ROOT.resolve()


def cards_path() -> Path:
    return learnenglish_root() / "miniprogram" / "data" / "cards.js"


def dist_root() -> Path:
    """Generated package mirror: dist/miniprogram/assets/..."""
    raw = os.environ.get("DRAWING_ENGINE_DIST")
    if raw:
        return Path(raw).expanduser().resolve()
    return (ENGINE_ROOT / "dist").resolve()


def miniprogram_out() -> Path:
    return dist_root() / "miniprogram"


def tmp_audio() -> Path:
    return ENGINE_ROOT / "tmp" / "audio-build"
