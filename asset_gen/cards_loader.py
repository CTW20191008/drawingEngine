import json
from pathlib import Path


def _parse_exported_json(path):
    raw = Path(path).read_text(encoding="utf-8")
    marker = "module.exports"
    start = raw.find(marker)
    if start < 0:
        raise RuntimeError(f"{path} missing module.exports")
    payload = raw[start + len(marker) :].lstrip()
    if payload.startswith("="):
        payload = payload[1:].lstrip()
    return json.loads(payload)


def load_cards(path):
    path = Path(path)
    folder = path.with_name("cards")
    if path.suffix == ".js" and folder.is_dir():
        cards = []
        for file in sorted(folder.glob("*.js")):
            cards.extend(_parse_exported_json(file))
        return sorted(cards, key=lambda card: card["number"])
    if path.suffix == ".js":
        return _parse_exported_json(path)
    return json.loads(path.read_text(encoding="utf-8"))
