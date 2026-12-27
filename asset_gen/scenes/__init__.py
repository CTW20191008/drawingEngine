from .camera import CAMERA, project_ground
from .compose import fit_hotspot, measure_scene_hotspots, paint_scene
from .layout import SCENE_LAYOUTS, SCENE_PLACEMENTS, placement_box, scene_hotspots
from .playground import SCENE_DRAWERS, paint_playground_backdrop, paint_playground_trees


def is_scene_card(card):
    return card.get("category") == "Scenes" or bool((card.get("ext") or {}).get("scene"))


__all__ = [
    "CAMERA",
    "SCENE_DRAWERS",
    "SCENE_LAYOUTS",
    "SCENE_PLACEMENTS",
    "fit_hotspot",
    "is_scene_card",
    "measure_scene_hotspots",
    "paint_playground_backdrop",
    "paint_playground_trees",
    "paint_scene",
    "placement_box",
    "project_ground",
    "scene_hotspots",
]
