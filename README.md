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

## Layout

- `asset_gen/` — Cell, primitives, recipes, drawers, render
- `scripts/generate_assets.py` — build into `dist/`
- `scripts/export_to_learnenglish.py` — sync `dist/` → learnEnglish assets
- `tests/` — engine unit tests (`PYTHONPATH=. python -m unittest discover -s tests`)
