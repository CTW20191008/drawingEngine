#!/usr/bin/env python3
"""Local face_front landmark annotator: http://127.0.0.1:8765"""

from __future__ import annotations

import base64
import io
import json
import re
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from PIL import Image, ImageDraw

from asset_gen.colors import MAIN_SIZE, PAPER, PANELS, RENDER_SCALE
from asset_gen.draw_common import rounded_panel
from asset_gen.kits.apply_learnenglish import apply_to_learnenglish
from asset_gen.kits.face_front import render_face_front
from asset_gen.kits.landmarks import landmarks_to_spec
from asset_gen.kits.pig_sculpt import SCULPT_FACE_FIT, clone_spec, default_pig_spec
from asset_gen.kits.species_profiles import get_profile, list_species
from asset_gen.render import compact_png, draw_frame

STATIC = ROOT / "tools" / "annotator"
SPECS = ROOT / "specs" / "faces"
DEMOS = ROOT / "dist" / "demos"
HOST, PORT = "127.0.0.1", 8765


def _b64_png(img: Image.Image) -> str:
    buf = io.BytesIO()
    compact_png(img).save(buf, format="PNG", optimize=True)
    return base64.b64encode(buf.getvalue()).decode("ascii")


def _render(spec: dict) -> Image.Image:
    scale = MAIN_SIZE * RENDER_SCALE
    canvas = Image.new("RGB", (scale, scale), PAPER)
    draw = ImageDraw.Draw(canvas)
    profile = get_profile(spec.get("species") or "cow")
    panel = tuple(profile.get("panel") or PANELS.get(profile["item_id"], (230, 230, 235)))
    box = (scale * 0.1, scale * 0.1, scale * 0.8, scale * 0.8)
    rounded_panel(draw, box, panel)
    render_face_front(draw, box, spec)
    draw_frame(draw, scale)
    return canvas.resize((MAIN_SIZE, MAIN_SIZE), Image.Resampling.LANCZOS)


def _json_response(handler: SimpleHTTPRequestHandler, code: int, payload: dict) -> None:
    body = json.dumps(payload).encode("utf-8")
    handler.send_response(code)
    handler.send_header("Content-Type", "application/json")
    handler.send_header("Content-Length", str(len(body)))
    handler.end_headers()
    handler.wfile.write(body)


def _safe_spec_path(name: str) -> Path | None:
    """Resolve a specs/faces/*.json path; reject path traversal."""
    raw = unquote(name).strip().replace("\\", "/")
    if "/" in raw or raw.startswith(".") or not raw.endswith(".json"):
        return None
    path = (SPECS / raw).resolve()
    if not str(path).startswith(str(SPECS.resolve())):
        return None
    if not path.is_file():
        return None
    return path


def _stable_stem(source: str, species: str, overwrite_name: str | None = None) -> str:
    """One canonical file per species+source (or explicit overwrite). No uuid spam."""
    if overwrite_name:
        name = Path(unquote(overwrite_name)).name
        if name.endswith(".json") and "/" not in name and "\\" not in name and not name.startswith("."):
            return Path(name).stem[:40]
    src = re.sub(r"[^\w\-]+", "_", Path(source or "face").stem)[:28] or "face"
    sp = re.sub(r"[^\w\-]+", "_", species or "cow")[:12]
    return f"{sp}_{src}"[:40]


def _build_from_landmarks(
    landmarks: dict,
    image_size: tuple[int, int],
    *,
    species: str,
    source: str,
    save: bool,
    overwrite_name: str | None = None,
) -> tuple[dict, Path | None, Path | None, Image.Image]:
    points = {k: (float(v[0]), float(v[1])) for k, v in landmarks.items()}
    spec = landmarks_to_spec(points, image_size, species=species, source=source)
    spec["landmarks_px"] = {k: [float(v[0]), float(v[1])] for k, v in landmarks.items()}
    out = _render(spec)
    spec_path = png_path = None
    if save:
        SPECS.mkdir(parents=True, exist_ok=True)
        DEMOS.mkdir(parents=True, exist_ok=True)
        stem = _stable_stem(source, species, overwrite_name)
        spec_path = SPECS / f"{stem}.json"
        png_path = DEMOS / f"{stem}.png"
        spec_path.write_text(json.dumps(spec, indent=2), encoding="utf-8")
        compact_png(out).save(png_path, format="PNG", optimize=True)
    return spec, spec_path, png_path, out


def _save_spec(spec: dict, *, overwrite_name: str | None = None) -> tuple[Path, Path, Image.Image]:
    SPECS.mkdir(parents=True, exist_ok=True)
    DEMOS.mkdir(parents=True, exist_ok=True)
    species = spec.get("species") or "pig"
    source = spec.get("source") or "sculpt"
    stem = _stable_stem(str(source), str(species), overwrite_name)
    out = _render(spec)
    spec_path = SPECS / f"{stem}.json"
    png_path = DEMOS / f"{stem}.png"
    spec_path.write_text(json.dumps(spec, indent=2), encoding="utf-8")
    compact_png(out).save(png_path, format="PNG", optimize=True)
    return spec_path, png_path, out


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(STATIC), **kwargs)

    def end_headers(self):
        # Annotator UI changes often — never cache JS/CSS/HTML.
        path = urlparse(self.path).path
        if path.endswith((".js", ".css", ".html")) or path in ("/", "/index.html"):
            self.send_header("Cache-Control", "no-store, max-age=0")
        super().end_headers()

    def log_message(self, fmt, *args):
        sys.stderr.write("%s - %s\n" % (self.address_string(), fmt % args))

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/api/species":
            _json_response(self, 200, {"species": list_species()})
            return

        if path == "/api/sculpt/default":
            qs = parse_qs(urlparse(self.path).query)
            sid = (qs.get("species") or ["pig"])[0]
            if sid != "pig":
                _json_response(self, 400, {"error": "sculpt default only for pig in this MVP"})
                return
            spec = default_pig_spec()
            _json_response(
                self,
                200,
                {"spec": spec, "face_fit": SCULPT_FACE_FIT, "mode": "sculpt"},
            )
            return

        if path.startswith("/api/species/"):
            sid = path[len("/api/species/") :]
            try:
                profile = get_profile(sid)
            except ValueError as exc:
                _json_response(self, 404, {"error": str(exc)})
                return
            _json_response(
                self,
                200,
                {
                    "id": sid,
                    "label": profile["label"],
                    "order": profile["order"],
                    "required": profile["required"],
                    "labels": profile["labels"],
                    "item_id": profile["item_id"],
                    "update_cover": bool(profile.get("update_cover")),
                },
            )
            return

        if path == "/api/specs":
            SPECS.mkdir(parents=True, exist_ok=True)
            items = []
            for p in sorted(SPECS.glob("*.json"), key=lambda x: x.stat().st_mtime, reverse=True):
                try:
                    data = json.loads(p.read_text(encoding="utf-8"))
                except Exception:  # noqa: BLE001
                    continue
                items.append(
                    {
                        "name": p.name,
                        "path": str(p.relative_to(ROOT)),
                        "source": data.get("source") or "",
                        "species": data.get("species") or "cow",
                        "image_size": data.get("image_size"),
                        "has_landmarks": bool(data.get("landmarks_px")),
                        "mtime": int(p.stat().st_mtime),
                    }
                )
            _json_response(self, 200, {"specs": items})
            return

        if path.startswith("/api/specs/"):
            name = path[len("/api/specs/") :]
            spec_path = _safe_spec_path(name)
            if not spec_path:
                _json_response(self, 404, {"error": "spec not found"})
                return
            data = json.loads(spec_path.read_text(encoding="utf-8"))
            _json_response(
                self,
                200,
                {
                    "name": spec_path.name,
                    "path": str(spec_path.relative_to(ROOT)),
                    "spec": data,
                    "landmarks_px": data.get("landmarks_px") or {},
                    "image_size": data.get("image_size"),
                    "source": data.get("source") or "",
                    "species": data.get("species") or "cow",
                },
            )
            return

        super().do_GET()

    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path
        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length) if length else b"{}"

        if path in ("/api/sculpt/render", "/api/sculpt/apply"):
            try:
                payload = json.loads(raw.decode("utf-8") or "{}")
                spec = payload.get("spec")
                if not isinstance(spec, dict) or spec.get("schema") != "face_front/v1":
                    raise ValueError("need face_front/v1 spec")
                spec = clone_spec(spec)
                spec["species"] = "pig"
                spec["mode"] = "sculpt"
                for ear in spec.get("ears") or []:
                    if ear.get("style") == "flop":
                        ear["free"] = True
                save = bool(payload.get("save", True))
                overwrite_name = payload.get("overwrite_name") or "pig_sculpt.json"
                if save:
                    spec_path, png_path, out = _save_spec(spec, overwrite_name=overwrite_name)
                else:
                    out = _render(spec)
                    spec_path = png_path = None
                result = {
                    "spec": spec,
                    "face_fit": SCULPT_FACE_FIT,
                    "spec_path": str(spec_path.relative_to(ROOT)) if spec_path else "",
                    "png_path": str(png_path.relative_to(ROOT)) if png_path else "",
                    "png_b64": _b64_png(out),
                }
                if path == "/api/sculpt/apply":
                    result["applied"] = apply_to_learnenglish(spec)
                _json_response(self, 200, result)
            except Exception as exc:  # noqa: BLE001
                _json_response(self, 400, {"error": str(exc)})
            return

        if path in ("/api/render", "/api/apply"):
            try:
                payload = json.loads(raw.decode("utf-8") or "{}")
                landmarks = payload.get("landmarks")
                image_b64 = payload.get("image_b64") or ""
                w = h = 512
                size = payload.get("image_size")
                if isinstance(size, (list, tuple)) and len(size) == 2:
                    w, h = int(size[0]), int(size[1])
                m = re.match(r"data:image/[^;]+;base64,(.+)", image_b64, re.S)
                if m:
                    img = Image.open(io.BytesIO(base64.b64decode(m.group(1))))
                    w, h = img.size

                overwrite_name = payload.get("overwrite_name") or payload.get("spec_name")

                # Import path: load landmarks from a saved spec.
                if not landmarks and payload.get("spec_name"):
                    loaded = _safe_spec_path(payload["spec_name"])
                    if not loaded:
                        raise ValueError("spec not found")
                    saved = json.loads(loaded.read_text(encoding="utf-8"))
                    landmarks = saved.get("landmarks_px")
                    if not landmarks:
                        raise ValueError(f"{loaded.name} has no landmarks_px — re-annotate once")
                    if saved.get("image_size"):
                        w, h = int(saved["image_size"][0]), int(saved["image_size"][1])
                    payload.setdefault("species", saved.get("species") or "cow")
                    payload.setdefault("source_name", saved.get("source") or loaded.stem)
                    overwrite_name = loaded.name

                if not landmarks:
                    raise ValueError("missing landmarks")

                spec, spec_path, png_path, out = _build_from_landmarks(
                    landmarks,
                    (w, h),
                    species=payload.get("species") or "cow",
                    source=payload.get("source_name") or "",
                    save=True,
                    overwrite_name=overwrite_name,
                )
                result = {
                    "spec": spec,
                    "spec_path": str(spec_path.relative_to(ROOT)) if spec_path else "",
                    "png_path": str(png_path.relative_to(ROOT)) if png_path else "",
                    "png_b64": _b64_png(out),
                }
                if path == "/api/apply":
                    result["applied"] = apply_to_learnenglish(spec)
                _json_response(self, 200, result)
            except Exception as exc:  # noqa: BLE001
                _json_response(self, 400, {"error": str(exc)})
            return

        self.send_error(404)


def main():
    httpd = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"Annotator: http://{HOST}:{PORT}")
    print("Ctrl+C to stop")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nbye")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
