# drawingEngine

Parameterized sticker / icon drawing engine used to generate learnEnglish card art.

learnEnglish **vendors** the finished PNGs (and optional audio); it does not keep the generator.

## Setup

```bash
cd /Users/zhuhao/code/drawingEngine
python -m venv .venv && source .venv/bin/activate   # or use conda env with Pillow
pip install -r requirements.txt
```

Default catalog path: sibling repo `../learnEnglish`. Override with:

```bash
export LEARN_ENGLISH_ROOT=/Users/zhuhao/code/learnEnglish
```

## Generate → export

```bash
# All card images into dist/miniprogram/assets/images
python scripts/generate_assets.py --images-only

# One card
python scripts/generate_assets.py --images-only --card card_animal_03

# Copy into learnEnglish (commit there as needed)
python scripts/export_to_learnenglish.py --images-only
```

Audio (macOS `say` + `afconvert`):

```bash
python scripts/generate_assets.py
python scripts/export_to_learnenglish.py
```


## Annotator MVP (landmark → render)

```bash
cd /Users/zhuhao/code/drawingEngine
python scripts/run_annotator.py
# open http://127.0.0.1:8765
# load a reference → click guided points → Done
```

Plan: `docs/superpowers/plans/2026-12-11-face-annotator-mvp.md`  
Spec example: `specs/faces/cow_03_anchor.json`  
CLI render: `python scripts/render_spec.py specs/faces/cow_03_anchor.json -o dist/demos/out.png`

## Design notes (keep)

- Farm cow reference anchor + reusable rules: `docs/plans/2026-12-11-farm-cow-reference-anchor.md`
- Reference → analysis → recipe pipeline design: `docs/plans/2026-12-11-reference-to-recipe-pipeline-design.md`
- Reference PNGs: `docs/references/farm-cow/`
- Front-face cow demo: `dist/demos/cow_front_anchor.png`

## Layout

- `asset_gen/` — Cell, primitives, recipes, drawers, render
- `scripts/generate_assets.py` — build into `dist/`
- `scripts/export_to_learnenglish.py` — sync `dist/` → learnEnglish assets
- `tests/` — engine unit tests (`PYTHONPATH=. python -m unittest discover -s tests`)
