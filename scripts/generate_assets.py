#!/usr/bin/env python3
"""Generate card images/audio into drawingEngine/dist from learnEnglish cards.js."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from asset_gen.audio import synthesize
from asset_gen.cards_loader import load_cards
from asset_gen.colors import PANELS
from asset_gen.draw_icons import DRAWERS
from asset_gen.paths import cards_path, dist_root, learnenglish_root, miniprogram_out
from asset_gen.render import active_skin, draw_cover, draw_main, draw_scene_cover, draw_scene_main, save_png
from asset_gen.scenes.hitmap import draw_scene_hitmap, save_hitmap, scene_hit_ids
from asset_gen.scenes import SCENE_DRAWERS, is_scene_card


def is_special_card(card):
    return card.get("category") == "Special" or bool((card.get("ext") or {}).get("special"))


def missing_item_ids(card):
    missing = []
    for item in card["items"]:
        item_id = item["id"]
        if item_id not in DRAWERS or item_id not in PANELS:
            missing.append(item_id)
    return missing


def missing_scene_ids(card):
    missing = []
    for item in card["items"]:
        if item["id"] not in SCENE_DRAWERS:
            missing.append(item["id"])
    return missing


def main():
    le = learnenglish_root()
    cards_file = cards_path()
    if not cards_file.is_file():
        print(f"cards not found: {cards_file}", file=sys.stderr)
        print("Set LEARN_ENGLISH_ROOT to the learnEnglish repo.", file=sys.stderr)
        return 1

    only = None
    args = [a for a in sys.argv[1:] if a != "--images-only"]
    images_only = "--images-only" in sys.argv
    if "--card" in args:
        i = args.index("--card")
        only = args[i + 1]
        del args[i : i + 2]

    print(f"learnEnglish: {le}")
    print(f"dist: {dist_root()}")
    cards = load_cards(cards_file)
    for card in cards:
        if only and card["cardId"] != only:
            continue
        if is_special_card(card):
            print(f"skip {card['cardId']}: special card")
            continue
        if is_scene_card(card):
            missing = missing_scene_ids(card)
            if missing:
                print(f"skip {card['cardId']}: missing scene drawer or hotspot for {', '.join(missing)}")
                continue
            skin = active_skin(card)
            main_path = save_png(draw_scene_main(card), skin["mainImage"])
            cover_path = save_png(draw_scene_cover(card), skin["coverImage"])
            hit_url = skin["mainImage"].replace("_main.png", "_hit.png")
            hit_path = save_hitmap(
                draw_scene_hitmap(card),
                miniprogram_out() / hit_url.lstrip("/"),
            )
            print(f"{main_path.name} {main_path.stat().st_size} bytes")
            print(f"{cover_path.name} {cover_path.stat().st_size} bytes")
            print(f"{hit_path.name} {hit_path.stat().st_size} bytes")
            if images_only:
                continue
            seen = set()
            for item in card["items"]:
                if item["audioUrl"] in seen:
                    continue
                seen.add(item["audioUrl"])
                audio = synthesize(item["word"], item["audioUrl"])
                print(f"{audio.name} {audio.stat().st_size} bytes")
            continue
        missing = missing_item_ids(card)
        if missing:
            print(f"skip {card['cardId']}: missing drawer or panel for {', '.join(missing)}")
            continue
        skin = active_skin(card)
        main_path = save_png(draw_main(card), skin["mainImage"])
        cover_path = save_png(draw_cover(card), skin["coverImage"])
        print(f"{main_path.name} {main_path.stat().st_size} bytes")
        print(f"{cover_path.name} {cover_path.stat().st_size} bytes")
        if images_only:
            continue
        for item in card["items"]:
            audio = synthesize(item["word"], item["audioUrl"])
            print(f"{audio.name} {audio.stat().st_size} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
