"""Default editable pig face_front spec for direct part sculpting."""

from __future__ import annotations

from copy import deepcopy
from typing import Any

from .species_profiles import get_profile

# Must match face_front._FACE_FIT so overlay handles line up with the PNG.
SCULPT_FACE_FIT = 0.48


def default_pig_spec(*, source: str = "sculpt") -> dict[str, Any]:
    profile = get_profile("pig")
    ear_fill = list(profile["ear_fill"])
    return {
        "schema": "face_front/v1",
        "species": "pig",
        "mode": "sculpt",
        "source": source,
        "image_size": [512, 512],
        "head": {
            "cx": 0.0,
            "cy": 0.0,
            "rx": 1.0,
            "ry": 0.72,
            "fill": list(profile["head_fill"]),
        },
        "muzzle": {
            "cx": 0.0,
            "cy": 0.28,
            "rx": 0.52,
            "ry": 0.34,
            "fill": list(profile["muzzle_fill"]),
        },
        "eyes": [
            {"cx": -0.34, "cy": -0.08, "rx": 0.12, "ry": 0.16, "r": 0.12},
            {"cx": 0.34, "cy": -0.08, "rx": 0.12, "ry": 0.16, "r": 0.12},
        ],
        "ears": [
            {
                "style": "flop",
                "free": True,
                "base": [-0.58, -0.58],
                "tip": [-1.2, 0.42],
                "fill": ear_fill,
            },
            {
                "style": "flop",
                "free": True,
                "base": [0.58, -0.58],
                "tip": [1.2, 0.42],
                "fill": ear_fill,
            },
        ],
        "nostrils": {"offset_x": 0.14, "r": 0.05},
        "horns": [],
    }


def clone_spec(spec: dict[str, Any]) -> dict[str, Any]:
    return deepcopy(spec)
