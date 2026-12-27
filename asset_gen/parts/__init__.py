"""Composable animal/part helpers built on primitives (narrow Lego kit)."""

from .bottle import bottle_body
from .face import child_face
from .farm import hoof_pad, leg_column, quad_stance, stub_feet
from .place import roof, sign, wall, window_oval, window_rect
from .scene_cloud import paint_scene_cloud
from .scene_person import paint_scene_torso, paint_scene_watcher, paint_turned_head
from .scene_tree import paint_scene_tree
from .sticker import sticker, sticker_shadow
from .vehicle import wheel

__all__ = [
    "bottle_body",
    "child_face",
    "hoof_pad",
    "leg_column",
    "paint_scene_cloud",
    "paint_scene_torso",
    "paint_scene_watcher",
    "paint_scene_tree",
    "paint_turned_head",
    "quad_stance",
    "roof",
    "sign",
    "sticker",
    "sticker_shadow",
    "stub_feet",
    "wall",
    "wheel",
    "window_oval",
    "window_rect",
]
