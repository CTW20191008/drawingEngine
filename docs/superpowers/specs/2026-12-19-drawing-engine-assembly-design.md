# Drawing Engine Assembly Design

**Date:** 2026-12-19  
**Status:** Approved  
**Repo:** drawingEngine

## Goal

Tighten the drawing stack now that the catalog has many cards and the later art is clearly stronger. Optimize drawing logic, primitives, and assembly. Keep published pictures looking the same: silhouette, color, and composition stay recognizable. Stroke and shadow may snap to the current shared tokens.

## Decisions

- Entry points stay the same: `scripts/generate_assets.py` still calls `DRAWERS[item_id](draw, box)`.
- learnEnglish catalog, hotspots, packages, and runtime code stay unchanged.
- Published PNGs are regenerated into `drawingEngine/dist` and compared with the current learnEnglish assets before any export.
- Face-annotator kits stay out of this pass.
- Ordinary catalog cards all use one generation path: `item_id` → recipe → primitives / parts.
- Judy's birthday cake card is a hand-drawn special. It stays a vendored image and is skipped by the generator.

## Architecture

Four layers:

1. **Tokens** — existing stroke, shadow, safe inset, and optical center.
2. **Primitives** — one shape each, in Cell-normalized coordinates.
3. **Parts** — reusable assemblies built only from primitives.
4. **Recipes** — one word, composed from parts and primitives.

`draw_icons` becomes a registry from `item_id` to recipe.

Data flow stays: hotspot box → `Cell` → recipe → primitives / parts → Pillow → existing PNG compacting.

## Primitives

Keep the current kit: `blob`, `capsule`, `capsule_between`, `bent_limb`, `poly`, `ring`, `highlight`, `ground_shadow`, `crescent`, `stem_leaf`, `wedge`, `dots`, `ridge`, `checker_band`, `digit_row`.

Add only shapes that recipes currently draw by hand:

- `round_rect` — normalized rounded rectangle for bottles and vehicle bodies.
- `rect` — hard-corner rectangle for walls, windows, and ground strips.
- `label` — fitted sign and bottle text, including the rotated shampoo label. Font loading lives here.

Wheels keep using `ring`. Number glyphs keep the current seven-segment drawing, moved behind a recipe.

Existing primitive signatures stay compatible.

## Parts

Extract a part only when it already repeats and can be reused by another word:

- `parts/vehicle.py` — tire plus hub, shared by car, bus, taxi, and truck.
- `parts/place.py` — wall, roof, rectangular window, oval window, and sign. Move the current `_building`, `_roof`, `_window`, `_rect`, and `_sign_text` helpers here.
- `parts/face.py` — the shared child face used by action recipes. Animal eyes stay in animal recipes, because pet faces and farm faces differ.
- `parts/bottle.py` — bottle body, neck, and cap for shampoo, body wash, lotion, and similar containers.
- `parts/farm.py` — unchanged farm legs.

A shape used by only one recipe stays in that recipe. Parts call primitives and do not use pixel coordinates.

## Migration order

Work in `dist` first. Compare each batch with the current published card before starting the next batch.

1. Add `round_rect`, `rect`, and `label`, with unit tests.
2. Extract parts, then switch existing place, action, and daily recipes onto them. Those cards should regenerate looking the same.
3. Move remaining pixel drawers to recipes, card by card:
   - Colors: red, blue, yellow, green, purple, pink, gray, brown
   - Fruits: apple, orange, grape
   - Body: eye, ear, nose, mouth
   - Pets: cat, dog, bird, fish, rabbit, bear, lion, elephant
   - Food: bread, milk, egg, rice, cake, cookie, candy, juice
   - Vehicles: car, bus, bike, taxi, plane, ship, train, truck
   - Numbers: one through twenty
4. Collapse `draw_icons` to a registry. Pixel coordinates remain only inside primitives and `label`.
5. Make `generate_assets.py` skip special cards on purpose, instead of treating them as missing drawers.

## Acceptance

- Silhouette, color, and composition match the current card to the eye.
- If a regenerated card looks different, stop on that card and adjust the recipe before continuing.
- Run `PYTHONPATH=. python3 -m unittest discover -s tests/asset_gen` and `PYTHONPATH=. python3 -m unittest discover -s tests/kits`.
- Do not change mini program pages, hotspots, packages, or the Judy cake card.
- Do not export over learnEnglish published PNGs, and do not commit, until the user asks.

## Out of scope

- Restyling later cards that already look right.
- Changing the face-annotator kits.
- Turning recipes into a declarative scene graph.
