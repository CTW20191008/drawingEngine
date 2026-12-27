from .layout import SCENE_LAYOUTS, scene_hotspots
from .playground import SCENE_DRAWERS, paint_playground_backdrop, paint_playground_trees


def is_scene_card(card):
    return card.get("category") == "Scenes" or bool((card.get("ext") or {}).get("scene"))


__all__ = [
    "SCENE_DRAWERS",
    "SCENE_LAYOUTS",
    "is_scene_card",
    "paint_playground_backdrop",
    "paint_playground_trees",
    "scene_hotspots",
]
