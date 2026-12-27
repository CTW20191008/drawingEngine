from PIL import Image, ImageDraw

from .colors import COVER_SIZE, FILLS, INK, MAIN_SIZE, PANELS, PAPER, RENDER_SCALE
from .draw_common import box_px, mix, rounded_panel, sticker_circle
from .draw_icons import DRAWERS
from .paths import miniprogram_out
from .scenes import SCENE_DRAWERS, paint_playground_backdrop, paint_playground_trees, scene_hotspots


def draw_frame(draw, size):
    margin = size * 0.022
    draw.rectangle([margin, margin, size - margin, size - margin], outline=INK, width=max(4, int(size * 0.006)))
    inner = margin + size * 0.012
    draw.rectangle([inner, inner, size - inner, size - inner], outline=INK, width=max(2, int(size * 0.002)))

def render_canvas(size, paint):
    canvas = Image.new("RGB", (size * RENDER_SCALE, size * RENDER_SCALE), PAPER)
    draw = ImageDraw.Draw(canvas)
    paint(draw, size * RENDER_SCALE)
    resized = canvas.resize((size, size), Image.Resampling.LANCZOS)
    return resized

def compact_png(img, colors=256):
    """Palette-quantize flat card art so the code package stays under 2MB."""
    if img.mode not in ("RGB", "RGBA"):
        img = img.convert("RGBA" if "A" in img.getbands() else "RGB")
    return img.quantize(colors=colors, method=Image.Quantize.MEDIANCUT)


def save_png(img, url):
    dest = miniprogram_out() / url.lstrip("/")
    dest.parent.mkdir(parents=True, exist_ok=True)
    compact_png(img).save(dest, format="PNG", optimize=True)
    return dest

def active_skin(card):
    skins = card.get("skins") or []
    for skin in skins:
        if skin.get("skinId") == card.get("defaultSkinId"):
            return skin
    return skins[0] if skins else {}

def draw_main(card):
    def paint(draw, size):
        for item in card["items"]:
            box = box_px(item["hotspot"], size)
            rounded_panel(draw, box, PANELS[item["id"]])
            DRAWERS[item["id"]](draw, box)
        draw_frame(draw, size)

    return render_canvas(MAIN_SIZE, paint)

def draw_cover(card):
    def paint(draw, size):
        margin = size * 0.08
        hero = card["items"][0]["id"]
        panel_fill = mix(PAPER, FILLS[hero], 0.08)
        rounded_panel(draw, (margin, margin, size - margin * 2, size - margin * 2), panel_fill)
        if card["cardId"].startswith("card_color_"):
            # Centered 2x2 (was 0.22/0.58 left-heavy)
            cells = [
                (0.35, 0.35, card["items"][0]["id"]),
                (0.65, 0.35, card["items"][1]["id"]),
                (0.35, 0.65, card["items"][2]["id"]),
                (0.65, 0.65, card["items"][3]["id"]),
            ]
            radius = size * 0.13
            for px, py, item_id in cells:
                sticker_circle(draw, size * px, size * py, radius, FILLS[item_id])
        else:
            hero_box = (size * 0.16, size * 0.14, size * 0.68, size * 0.72)
            DRAWERS[hero](draw, hero_box)
        draw_frame(draw, size)

    return render_canvas(COVER_SIZE, paint)

def _paint_scene(draw, size, card):
    paint_playground_backdrop(draw, size)
    paint_playground_trees(draw, size)
    boxes = scene_hotspots(card["cardId"])
    for item in card["items"]:
        box = box_px(boxes[item["id"]], size)
        SCENE_DRAWERS[item["id"]](draw, box)
    draw_frame(draw, size)

def draw_scene_main(card):
    return render_canvas(MAIN_SIZE, lambda draw, size: _paint_scene(draw, size, card))

def draw_scene_cover(card):
    return render_canvas(COVER_SIZE, lambda draw, size: _paint_scene(draw, size, card))
