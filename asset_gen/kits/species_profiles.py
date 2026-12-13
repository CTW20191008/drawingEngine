"""Species profiles for face_front annotator: landmarks, labels, sheet slots."""

from __future__ import annotations

from typing import Any

# How the UI/engine knows cow vs pig: user picks species; it is stored on the
# spec and drives landmark order, paint recipe, and which animals3 cell to patch.

SPECIES: dict[str, dict[str, Any]] = {
    "cow": {
        "label": "牛 Cow",
        "item_id": "item_cow",
        "panel": (236, 236, 240),
        "head_fill": (252, 252, 254),
        "muzzle_fill": (244, 176, 186),
        "ear_fill": (40, 40, 44),
        "ear_style": "oval",  # side lobes
        "has_horns": True,
        "has_patch": True,
        "hotspot": {"x": 5, "y": 5, "width": 42, "height": 42},  # animals3 top-left
        "update_cover": True,  # cow is cover hero
        "face_fit": 0.48,
        "apply_fill": 0.66,  # wide ears — keep clear side gutter
        "order": [
            "head_center",
            "head_right",
            "head_bottom",
            "muzzle_center",
            "muzzle_right",
            "eye_left",
            "eye_right",
            "horn_left_base",
            "horn_left_tip",
            "horn_right_base",
            "horn_right_tip",
            "ear_left",
            "ear_right",
            "patch_center",
            "patch_edge",
        ],
        "required": [
            "head_center",
            "head_right",
            "head_bottom",
            "muzzle_center",
            "muzzle_right",
            "eye_left",
            "eye_right",
            "horn_left_base",
            "horn_left_tip",
            "horn_right_base",
            "horn_right_tip",
            "ear_left",
            "ear_right",
        ],
        "labels": {
            "head_center": "头中心（两眼之间偏上）",
            "head_right": "头右缘（脸颊最右，别点耳朵）",
            "head_bottom": "下巴最底",
            "muzzle_center": "鼻盘中心",
            "muzzle_right": "鼻盘右缘",
            "eye_left": "左眼",
            "eye_right": "右眼",
            "horn_left_base": "左角根（额头上、角与头交界，靠上）",
            "horn_left_tip": "左角尖（角的最高点）",
            "horn_right_base": "右角根（额头上、角与头交界，靠上）",
            "horn_right_tip": "右角尖（角的最高点）",
            "ear_left": "左耳最外侧",
            "ear_right": "右耳最外侧",
            "patch_center": "脸斑中心",
            "patch_edge": "脸斑外缘（定斑大小，可选）",
        },
    },
    "pig": {
        "label": "猪 Pig",
        "item_id": "item_pig",
        "panel": (248, 224, 224),
        "head_fill": (248, 196, 196),
        "muzzle_fill": (232, 160, 168),
        "ear_fill": (236, 164, 172),
        "ear_style": "flop",  # large drooping ears
        "has_horns": False,
        "has_patch": False,
        "hotspot": {"x": 53, "y": 5, "width": 42, "height": 42},  # animals3 top-right
        "update_cover": False,
        "face_fit": 0.48,
        "apply_fill": 0.68,
        "order": [
            "head_center",
            "head_right",
            "head_bottom",
            "muzzle_center",
            "muzzle_right",
            "eye_left",
            "eye_right",
            "ear_left_base",
            "ear_left_tip",
            "ear_right_base",
            "ear_right_tip",
        ],
        "required": [
            "head_center",
            "head_right",
            "head_bottom",
            "muzzle_center",
            "muzzle_right",
            "eye_left",
            "eye_right",
            "ear_left_base",
            "ear_left_tip",
            "ear_right_base",
            "ear_right_tip",
        ],
        "labels": {
            "head_center": "头中心",
            "head_right": "头右缘（脸颊，别点耳朵）",
            "head_bottom": "下巴最底",
            "muzzle_center": "鼻头中心（椭圆盘）",
            "muzzle_right": "鼻头右缘",
            "eye_left": "左眼",
            "eye_right": "右眼",
            "ear_left_base": "左耳根（耳与头交界，靠上）",
            "ear_left_tip": "左耳尖（耷拉耳最低/最外）",
            "ear_right_base": "右耳根（耳与头交界，靠上）",
            "ear_right_tip": "右耳尖（耷拉耳最低/最外）",
        },
    },
}


def get_profile(species: str) -> dict[str, Any]:
    key = (species or "cow").lower().strip()
    if key not in SPECIES:
        raise ValueError(f"unsupported species: {species} (want: {', '.join(SPECIES)})")
    return SPECIES[key]


def list_species() -> list[dict[str, str]]:
    return [{"id": k, "label": v["label"]} for k, v in SPECIES.items()]
