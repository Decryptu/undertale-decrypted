"""Render the procedural Underground map from data/map_geometry.json.

Produces:
  - site/assets/maps/underground.png    (high-res room-accurate atlas)
  - site/assets/maps/maps_meta.json     (exact room & area pixel coordinates)

Both the Player Hub interactive map and the PopTracker pack share this exact
projection so room pins align with zero drift.

Usage:
    python tools/render_maps.py           # render map and metadata
    python tools/render_maps.py --check   # verify maps_meta.json is up to date
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
GEOMETRY_PATH = ROOT / "data" / "map_geometry.json"
DEFAULT_OUT_DIR = ROOT / "site" / "assets" / "maps"

CANVAS_W = 2048
CANVAS_H = 1160
PAD_X = 76
PAD_TOP = 92
PAD_BOTTOM = 68

# Undertale biome palettes: (room_fill, room_stroke, check_fill, zone_wash, label_rgb)
AREA_PALETTE: dict[str, tuple[tuple[int, int, int], tuple[int, int, int], tuple[int, int, int], tuple[int, int, int], tuple[int, int, int]]] = {
    "hub":       ((34, 34, 42),  (255, 255, 255), (56, 52, 24),  (255, 255, 160), (255, 255, 0)),
    "ruins":     ((44, 18, 54),  (204, 102, 224), (72, 28, 88),  (168, 64, 196),  (228, 146, 255)),
    "snowdin":   ((16, 40, 58),  (92, 220, 255),  (24, 64, 92),  (64, 182, 232),  (132, 236, 255)),
    "waterfall": ((14, 28, 64),  (86, 152, 255),  (24, 48, 104), (54, 114, 226),  (128, 184, 255)),
    "hotland":   ((56, 24, 12),  (255, 134, 52),  (92, 38, 18),  (228, 96, 36),   (255, 164, 92)),
    "core":      ((24, 34, 46),  (154, 196, 228), (38, 56, 76),  (112, 158, 196), (190, 222, 248)),
    "new_home":  ((48, 40, 18),  (255, 218, 86),  (78, 64, 24),  (214, 178, 54),  (255, 232, 122)),
}

EDGE_COLORS: dict[str, tuple[int, int, int, int]] = {
    "portal":   (180, 188, 212, 130),
    "story":    (220, 228, 255, 150),
    "bridge":   (112, 186, 255, 165),
    "fall":     (255, 110, 110, 165),
    "boss":     (255, 224, 80, 195),
    "elevator": (255, 164, 72, 175),
    "hub":      (255, 255, 140, 95),
}


def _seed_rng(key: str) -> random.Random:
    digest = hashlib.sha256(key.encode("utf-8")).digest()
    return random.Random(int.from_bytes(digest[:8], "big"))


def load_font(size: int, bold: bool = False):
    from PIL import ImageFont

    candidates = (
        ("consolab.ttf", "lucon.ttf", "DejaVuSansMono-Bold.ttf", "courbd.ttf")
        if bold
        else ("consola.ttf", "lucon.ttf", "DejaVuSansMono.ttf", "cour.ttf")
    )
    for name in candidates:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def draw_dashed_line(
    draw: Any,
    p0: tuple[float, float],
    p1: tuple[float, float],
    fill: tuple[int, int, int, int],
    width: int = 2,
    dash: float = 8.0,
    gap: float = 6.0,
) -> None:
    x0, y0 = p0
    x1, y1 = p1
    dist = math.hypot(x1 - x0, y1 - y0)
    if dist < 1.0:
        return
    dx = (x1 - x0) / dist
    dy = (y1 - y0) / dist
    pos = 0.0
    while pos < dist:
        end = min(dist, pos + dash)
        draw.line(
            ((x0 + dx * pos, y0 + dy * pos), (x0 + dx * end, y0 + dy * end)),
            fill=fill,
            width=width,
        )
        pos += dash + gap


def draw_save_star(draw: Any, cx: float, cy: float, r: float = 4.2) -> None:
    """Draw a tiny iconic 4-point yellow SAVE star."""
    inner = r * 0.36
    pts = [
        (cx, cy - r),
        (cx + inner, cy - inner),
        (cx + r, cy),
        (cx + inner, cy + inner),
        (cx, cy + r),
        (cx - inner, cy + inner),
        (cx - r, cy),
        (cx - inner, cy - inner),
    ]
    draw.polygon(pts, fill=(255, 255, 60, 245))


def compute_projection(geom: dict[str, Any]) -> dict[str, Any]:
    bw = float(geom["bounds"]["width"])
    bh = float(geom["bounds"]["height"])
    avail_w = CANVAS_W - PAD_X * 2
    avail_h = CANVAS_H - PAD_TOP - PAD_BOTTOM
    scale = min(avail_w / max(bw, 1.0), avail_h / max(bh, 1.0))
    offset_x = (CANVAS_W - bw * scale) * 0.5
    offset_y = PAD_TOP + (avail_h - bh * scale) * 0.5

    def tx(wx: float) -> float:
        return round(offset_x + wx * scale, 1)

    def ty(wy: float) -> float:
        return round(offset_y + wy * scale, 1)

    areas_meta: dict[str, Any] = {}
    for area_id, a in geom["areas"].items():
        x0 = tx(a["x"])
        y0 = ty(a["y"])
        w = round(a["w"] * scale, 1)
        h = round(a["h"] * scale, 1)
        areas_meta[area_id] = {
            "name": a["name"],
            "x": x0,
            "y": y0,
            "w": w,
            "h": h,
            "cx": round(x0 + w * 0.5, 1),
            "cy": round(y0 + h * 0.5, 1),
            "room_count": a["room_count"],
        }

    rooms_meta: dict[str, Any] = {}
    for room_id, r in geom["rooms"].items():
        cx = tx(r["x"])
        cy = ty(r["y"])
        rw = round(r["w"] * scale, 1)
        rh = round(r["h"] * scale, 1)
        rooms_meta[room_id] = {
            "area": r["area"],
            "x": cx,
            "y": cy,
            "w": rw,
            "h": rh,
            "pixel_w": r["pixel_w"],
            "pixel_h": r["pixel_h"],
            "savepoint": r["savepoint"],
            "checks": r["checks"],
        }

    return {
        "projection": {"width": CANVAS_W, "height": CANVAS_H, "scale": round(scale, 4)},
        "areas": areas_meta,
        "rooms": rooms_meta,
    }


def render_atlas(geom: dict[str, Any], meta: dict[str, Any]):
    from PIL import Image, ImageDraw

    base = Image.new("RGBA", (CANVAS_W, CANVAS_H), (5, 5, 10, 255))
    bg_draw = ImageDraw.Draw(base)

    # Subtle pixel-grid backdrop (drawn on overlay so alpha blends properly)
    grid_layer = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grid_layer)
    grid_step = 48
    for x in range(grid_step, CANVAS_W, grid_step):
        gd.line(((x, 22), (x, CANVAS_H - 22)), fill=(255, 255, 255, 11), width=1)
    for y in range(grid_step, CANVAS_H, grid_step):
        gd.line(((22, y), (CANVAS_W - 22, y)), fill=(255, 255, 255, 11), width=1)

    # Faint twinkling pixel stars in the void
    rng = _seed_rng("undertale-underground-stars")
    for _ in range(140):
        sx = rng.randint(28, CANVAS_W - 28)
        sy = rng.randint(28, CANVAS_H - 28)
        sz = 2 if rng.random() > 0.72 else 1
        alpha = rng.randint(40, 120)
        gd.rectangle((sx, sy, sx + sz, sy + sz), fill=(255, 255, 255, alpha))
    base = Image.alpha_composite(base, grid_layer)

    # Zone wash containers
    zone_layer = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    zd = ImageDraw.Draw(zone_layer)
    font_zone = load_font(18, bold=True)
    font_title = load_font(22, bold=True)
    font_sub = load_font(13, bold=False)

    for area_id, a in meta["areas"].items():
        _, stroke, _, wash, label_col = AREA_PALETTE[area_id]
        pad = 22 if area_id == "hub" else 18
        x0 = a["x"] - pad
        y0 = a["y"] - pad - 24
        x1 = a["x"] + a["w"] + pad
        y1 = a["y"] + a["h"] + pad
        zd.rectangle((x0, y0, x1, y1), fill=(wash[0], wash[1], wash[2], 24), outline=(stroke[0], stroke[1], stroke[2], 145), width=2)
        # Header tag
        label = a["name"].upper()
        zd.text((x0 + 10, y0 + 5), label, fill=(*label_col, 245), font=font_zone)

    base = Image.alpha_composite(base, zone_layer)

    # Corridor & portal edges
    edge_layer = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    ed = ImageDraw.Draw(edge_layer)
    rooms = meta["rooms"]
    for edge in geom["edges"]:
        a_id, b_id, kind = edge["a"], edge["b"], edge["kind"]
        if a_id not in rooms or b_id not in rooms:
            continue
        ra, rb = rooms[a_id], rooms[b_id]
        p0 = (ra["x"], ra["y"])
        p1 = (rb["x"], rb["y"])
        cross_area = ra["area"] != rb["area"]
        col = EDGE_COLORS.get(kind, EDGE_COLORS["portal"])
        if cross_area:
            col = (col[0], col[1], col[2], 55)
            draw_dashed_line(ed, p0, p1, fill=col, width=1, dash=6.0, gap=8.0)
        elif kind in ("hub", "elevator", "fall"):
            draw_dashed_line(ed, p0, p1, fill=col, width=2, dash=7.0, gap=6.0)
        else:
            ed.line((p0, p1), fill=col, width=2)
    base = Image.alpha_composite(base, edge_layer)

    # Rooms
    room_layer = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    rd = ImageDraw.Draw(room_layer)
    for room_id, r in rooms.items():
        fill, stroke, check_fill, _, _ = AREA_PALETTE[r["area"]]
        x0 = r["x"] - r["w"] * 0.5
        y0 = r["y"] - r["h"] * 0.5
        x1 = r["x"] + r["w"] * 0.5
        y1 = r["y"] + r["h"] * 0.5
        has_checks = r["checks"] > 0
        body = check_fill if has_checks else fill
        border_a = 245 if has_checks else 165
        border_w = 2 if has_checks else 1
        rd.rectangle((x0, y0, x1, y1), fill=(*body, 235), outline=(*stroke, border_a), width=border_w)
        if r["savepoint"]:
            draw_save_star(rd, x1 - 5.5, y0 + 5.5, r=3.8)
    base = Image.alpha_composite(base, room_layer)

    # Crisp Undertale dialogue-box outer frame & header
    frame_draw = ImageDraw.Draw(base)
    frame_draw.rectangle((10, 10, CANVAS_W - 11, CANVAS_H - 11), outline=(255, 255, 255, 235), width=3)
    frame_draw.rectangle((18, 18, CANVAS_W - 19, CANVAS_H - 19), outline=(255, 255, 255, 55), width=1)
    frame_draw.text((34, 28), "* THE UNDERGROUND — ROOM ATLAS", fill=(255, 255, 0, 245), font=font_title)
    frame_draw.text(
        (34, 56),
        f"{len(rooms)} rooms extracted from UNDERTALE data.win · Yellow stars mark SAVE points · Dashed amber lines mark Hotland elevators",
        fill=(185, 185, 200, 215),
        font=font_sub,
    )

    # Legend in bottom-right
    lx = CANVAS_W - 430
    ly = CANVAS_H - 46
    draw_save_star(frame_draw, lx + 8, ly + 8, r=4.5)
    frame_draw.text((lx + 20, ly + 1), "SAVE Point", fill=(230, 230, 230, 215), font=font_sub)
    frame_draw.rectangle((lx + 122, ly + 2, lx + 138, ly + 14), fill=(72, 28, 88, 235), outline=(204, 102, 224, 245), width=2)
    frame_draw.text((lx + 146, ly + 1), "Room with checks", fill=(230, 230, 230, 215), font=font_sub)
    draw_dashed_line(frame_draw, (lx + 286, ly + 8), (lx + 314, ly + 8), fill=EDGE_COLORS["elevator"], width=2, dash=5, gap=4)
    frame_draw.text((lx + 322, ly + 1), "Elevator", fill=(230, 230, 230, 215), font=font_sub)

    return base.convert("RGB")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--geometry", type=Path, default=GEOMETRY_PATH)
    ap.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    ap.add_argument("--check", action="store_true", help="Fail if maps_meta.json or underground.png is missing/out of date")
    args = ap.parse_args()

    geom = json.loads(args.geometry.read_text(encoding="utf-8"))
    meta = compute_projection(geom)
    meta_text = json.dumps(meta, indent=2) + "\n"
    meta_path = args.out_dir / "maps_meta.json"
    png_path = args.out_dir / "underground.png"

    if args.check:
        if not meta_path.is_file() or meta_path.read_text(encoding="utf-8") != meta_text:
            print(f"{meta_path} is out of date; run python tools/render_maps.py", file=sys.stderr)
            return 1
        if not png_path.is_file():
            print(f"{png_path} is missing; run python tools/render_maps.py", file=sys.stderr)
            return 1
        print("Map assets are up to date.")
        return 0

    args.out_dir.mkdir(parents=True, exist_ok=True)
    meta_path.write_text(meta_text, encoding="utf-8", newline="\n")
    img = render_atlas(geom, meta)
    img.save(png_path, format="PNG", optimize=True)
    print(f"Wrote {png_path} ({png_path.stat().st_size:,} bytes) and {meta_path} ({len(meta['rooms'])} rooms)")
    return 0


if __name__ == "__main__":
    import sys
    raise SystemExit(main())
