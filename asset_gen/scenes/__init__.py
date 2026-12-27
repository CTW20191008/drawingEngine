from .backdrop import paint_park_backdrop
from .camera import CAMERA, cam_point, project_ground
from .compose import paint_scene
from .hitmap import compose_scene_hitmap, draw_scene_hitmap, save_hitmap, scene_hit_ids
from .layout import SCENE_PLACEMENTS, placement_box
from .playground import SCENE_DRAWERS, paint_playground_backdrop, paint_playground_trees
from .shadow import scene_contact_shadow
from .stroke import scene_capsule_between


def is_scene_card(card):
    return card.get("category") == "Scenes" or bool((card.get("ext") or {}).get("scene"))


__all__ = [
    "CAMERA",
    "SCENE_DRAWERS",
    "SCENE_PLACEMENTS",
    "cam_point",
    "compose_scene_hitmap",
    "draw_scene_hitmap",
    "is_scene_card",
    "paint_park_backdrop",
    "paint_playground_backdrop",
    "paint_playground_trees",
    "paint_scene",
    "placement_box",
    "project_ground",
    "save_hitmap",
    "scene_capsule_between",
    "scene_contact_shadow",
    "scene_hit_ids",
]
