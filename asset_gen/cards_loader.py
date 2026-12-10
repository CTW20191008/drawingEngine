import json
from pathlib import Path


def load_cards(path):
    path = Path(path)
    raw = path.read_text(encoding="utf-8")
    if path.suffix == ".js":
        marker = "module.exports"
        start = raw.find(marker)
        if start < 0:
            raise RuntimeError("cards.js missing module.exports")
        payload = raw[start + len(marker) :].lstrip()
        if payload.startswith("="):
            payload = payload[1:].lstrip()
        return json.loads(payload)
    return json.loads(raw)
