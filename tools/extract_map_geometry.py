"""Extract room-accurate map geometry from UNDERTALE's data.win and er_data.py.

Reads only room dimensions, door positions, and SAVE point markers from data.win
(no textures, sprites, audio, or game code are extracted or saved) and combines
them with the world's portal graph in apworld/undertale_beta/er_data.py.

Writes data/map_geometry.json as the single source of truth for both the Player
Hub interactive map (site/assets/maps/) and the PopTracker pack (tracker/).

Usage:
    python tools/extract_map_geometry.py                    # extract from Steam data.win
    python tools/extract_map_geometry.py --raw-rooms PATH   # reuse dumped raw_rooms.json
"""
from __future__ import annotations

import argparse
import collections
import json
import math
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from build_tracker import load_world_tables  # noqa: E402

STEAM_DATA_WIN = Path(r"C:\Program Files (x86)\Steam\steamapps\common\Undertale\data.win")
UTMT_CLI = ROOT / "local" / "tools" / "utmt-cli" / "UndertaleModCli.exe"
EXTRACT_CSX = ROOT / "tools" / "extract_rooms.csx"
DEFAULT_OUTPUT = ROOT / "data" / "map_geometry.json"

# Canonical story / elevator / fall transitions that connect components not linked by portal_mapping.
EXTRA_EDGES: list[tuple[str, str, str]] = [
    ("room_water8", "room_water9", "story"),
    ("room_water_undynebridge", "room_water_undynebridgeend", "bridge"),
    ("room_water_undynebridgeend", "room_water_trashzone1", "fall"),
    ("room_water20", "room_water21", "story"),
    ("room_water21", "room_water_undynefinal", "story"),
    ("room_water_undynefinal", "room_fire2", "story"),
    ("room_fire2", "room_fire_prelab", "story"),
    ("room_fire_elevator_l1", "room_fire_elevator_r1", "elevator"),
    ("room_fire_elevator_r1", "room_fire_elevator_r2", "elevator"),
    ("room_fire_elevator_r2", "room_fire_elevator_l2", "elevator"),
    ("room_fire_elevator_l2", "room_fire_elevator_l3", "elevator"),
    ("room_fire_elevator_l3", "room_fire_elevator_r3", "elevator"),
    ("room_fire_elevator_r3", "room_fire_elevator", "elevator"),
    ("room_fire_core_premett", "room_fire_core_metttest", "boss"),
    ("room_fire_core_metttest", "room_fire_core_final", "story"),
]

# Entry and goal/end rooms per area for spine layout.
AREA_SPINES: dict[str, tuple[str, str]] = {
    "hub": ("room_area1", "room_area1"),
    "ruins": ("room_area1_2", "room_basement4"),
    "snowdin": ("room_tundra1", "room_fogroom"),
    "waterfall": ("room_water1", "room_water20"),
    "hotland": ("room_fire_prelab", "room_fire_hotellobby"),
    "core": ("room_fire_core1", "room_fire_core_final"),
    "new_home": ("room_castle_elevatorout", "room_castle_throneroom"),
}

AREA_TITLES: dict[str, str] = {
    "hub": "Hub",
    "ruins": "Ruins",
    "snowdin": "Snowdin",
    "waterfall": "Waterfall",
    "hotland": "Hotland",
    "core": "CORE",
    "new_home": "New Home",
}


def dump_raw_rooms(data_win: Path, utmt_cli: Path, out_path: Path) -> dict[str, Any]:
    if not utmt_cli.is_file():
        raise SystemExit(f"UndertaleModTool CLI not found at {utmt_cli}")
    if not data_win.is_file():
        raise SystemExit(f"Steam data.win not found at {data_win}")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    run = subprocess.run(
        [str(utmt_cli), "load", str(data_win), "-s", str(EXTRACT_CSX)],
        env={**os.environ, "UT_ROOMS_OUT": str(out_path)},
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=60,
    )
    if run.returncode != 0 or not out_path.is_file():
        raise SystemExit(f"Room extraction failed:\n{run.stdout[-1500:]}\n{run.stderr[-1500:]}")
    return json.loads(out_path.read_text(encoding="utf-8"))


def room_box_size(pixel_w: int, pixel_h: int) -> tuple[float, float]:
    """Convert real GameMaker room pixels to readable proportional map units."""
    # Base unit: 320x240 screen -> ~1.10 x 0.85 map units.
    # Square-root compression keeps wide corridors (e.g. 2720px Snowdin Town) clearly wide
    # without making normal rooms microscopic.
    w = max(0.85, min(3.4, math.sqrt(max(pixel_w, 160) / 320.0) * 1.10))
    h = max(0.75, min(2.4, math.sqrt(max(pixel_h, 160) / 240.0) * 0.85))
    return round(w, 3), round(h, 3)


def shortest_path(adj: dict[str, list[str]], start: str, goal: str, allowed: set[str]) -> list[str]:
    if start not in allowed:
        return []
    if start == goal:
        return [start]
    q = collections.deque([(start, [start])])
    seen = {start}
    while q:
        u, path = q.popleft()
        for v in adj.get(u, []):
            if v not in allowed or v in seen:
                continue
            if v == goal:
                return path + [v]
            seen.add(v)
            q.append((v, path + [v]))
    return [start]


def preferred_branch_dir(parent_raw: dict[str, Any], child_idx: int) -> int:
    """Use door Y coordinates in data.win to bias upward vs downward offshoots."""
    doors = parent_raw.get("doors", [])
    h = max(1, parent_raw.get("height", 240))
    top_doors = sum(1 for d in doors if d["y"] < h * 0.35)
    bot_doors = sum(1 for d in doors if d["y"] > h * 0.65)
    if top_doors > bot_doors and child_idx == 0:
        return -1  # north / above
    if bot_doors > top_doors and child_idx == 0:
        return 1   # south / below
    return -1 if child_idx % 2 == 0 else 1


def layout_linear_area(
    area_id: str,
    rooms: list[str],
    adj: dict[str, list[str]],
    sizes: dict[str, tuple[float, float]],
    raw_rooms: dict[str, Any],
    max_row_w: float = 28.0,
) -> dict[str, tuple[float, float]]:
    """Place an area's rooms along its main progression spine with perpendicular branches."""
    allowed = set(rooms)
    start, goal = AREA_SPINES[area_id]
    spine = shortest_path(adj, start, goal, allowed)
    spine_set = set(spine)

    coords: dict[str, tuple[float, float]] = {}

    # 1. Lay out the main spine left-to-right, wrapping into a clean serpentine row if wide.
    x = 0.0
    y = 0.0
    row_dir = 1
    row_step_y = 4.6
    gap_x = 0.45

    for i, r in enumerate(spine):
        w, h = sizes[r]
        if i > 0:
            prev_w, _ = sizes[spine[i - 1]]
            step = (prev_w + w) * 0.5 + gap_x
            if (row_dir == 1 and x + step > max_row_w) or (row_dir == -1 and x - step < 0):
                y += row_step_y
                row_dir *= -1
            else:
                x += row_dir * step
        coords[r] = (x, y)

    # 2. BFS out from spine rooms to place every side branch cleanly north/south.
    placed = set(coords.keys())
    branch_counts: dict[str, int] = collections.defaultdict(int)
    q = collections.deque(spine)
    while q:
        u = q.popleft()
        ux, uy = coords[u]
        uw, uh = sizes[u]
        neighbors = [v for v in adj.get(u, []) if v in allowed and v not in placed]
        for v in neighbors:
            vw, vh = sizes[v]
            idx = branch_counts[u]
            branch_counts[u] += 1
            if u in spine_set:
                sign = preferred_branch_dir(raw_rooms.get(u, {}), idx)
                spread = ((idx // 2) * 1.45) * (1 if idx % 2 == 0 else -1)
                vx = ux + spread
                vy = uy + sign * ((uh + vh) * 0.5 + 0.65)
            else:
                # Continue away from the spine
                dy = 1.0 if uy >= 0 else -1.0
                vx = ux + (idx * 1.35 - (len(neighbors) - 1) * 0.65) * 0.9
                vy = uy + dy * ((uh + vh) * 0.5 + 0.55)
            coords[v] = (vx, vy)
            placed.add(v)
            q.append(v)

    # 3. Any remaining unplaced rooms (disconnected pockets) go in a tidy row below.
    unplaced = [r for r in sorted(rooms) if r not in placed]
    if unplaced:
        max_y = max((cy for _, cy in coords.values()), default=0.0) + 2.8
        ux = 0.0
        for r in unplaced:
            w, _ = sizes[r]
            coords[r] = (ux, max_y)
            ux += w + 0.6

    return resolve_overlaps(coords, sizes, pad=0.28)


def layout_hotland(
    rooms: list[str],
    adj: dict[str, list[str]],
    sizes: dict[str, tuple[float, float]],
    raw_rooms: dict[str, Any],
) -> dict[str, tuple[float, float]]:
    """Stack Hotland's 3 elevator floors (F1 Lab -> F2 Apron/News -> F3 Spider/Resort)."""
    # Partition Hotland by its 3 elevator-separated floor components (ignoring elevator edges).
    floor_adj: dict[str, list[str]] = collections.defaultdict(list)
    allowed = set(rooms)
    elevator_pairs = {
        frozenset((a, b)) for a, b, kind in EXTRA_EDGES if kind == "elevator"
    }
    for u in rooms:
        for v in adj.get(u, []):
            if v in allowed and frozenset((u, v)) not in elevator_pairs:
                floor_adj[u].append(v)

    floor_seeds = [
        ("room_fire_prelab", "room_fire_elevator_r1"),      # Floor 1 (bottom)
        ("room_fire_elevator_r2", "room_fire_elevator_l2"), # Floor 2 (middle)
        ("room_fire_elevator_l3", "room_fire_hotellobby"),  # Floor 3 (top)
    ]

    assigned: set[str] = set()
    floors: list[tuple[str, str, list[str]]] = []
    for start, end in floor_seeds:
        if start not in allowed:
            continue
        comp: list[str] = []
        q = collections.deque([start])
        seen = {start}
        while q:
            u = q.popleft()
            comp.append(u)
            for v in floor_adj.get(u, []):
                if v not in seen:
                    seen.add(v)
                    q.append(v)
        assigned.update(comp)
        floors.append((start, end, comp))

    # Any leftover room (e.g. room_fire_elevator) joins Floor 3.
    leftover = [r for r in sorted(rooms) if r not in assigned]
    if leftover and floors:
        floors[-1][2].extend(leftover)

    coords: dict[str, tuple[float, float]] = {}
    y_cursor = 0.0
    # Place Floor 3 at top, Floor 2 middle, Floor 1 bottom — matching Hotland's elevator layout.
    for floor_idx, (start, end, comp) in enumerate(reversed(floors)):
        comp_set = set(comp)
        spine = shortest_path(floor_adj, start, end, comp_set)
        # Floor 2 goes right-to-left (R2 -> L2) in game! Reverse its visual order so R2 aligns under R1/R3.
        if floor_idx == 1:
            spine = list(reversed(spine))
        sub: dict[str, tuple[float, float]] = {}
        x = 0.0
        for i, r in enumerate(spine):
            w, _ = sizes[r]
            if i > 0:
                pw, _ = sizes[spine[i - 1]]
                x += (pw + w) * 0.5 + 0.42
            sub[r] = (x, 0.0)
        placed = set(sub.keys())
        bcount: dict[str, int] = collections.defaultdict(int)
        q = collections.deque(spine)
        while q:
            u = q.popleft()
            ux, uy = sub[u]
            uw, uh = sizes[u]
            for v in floor_adj.get(u, []):
                if v in comp_set and v not in placed:
                    vw, vh = sizes[v]
                    idx = bcount[u]
                    bcount[u] += 1
                    sign = preferred_branch_dir(raw_rooms.get(u, {}), idx)
                    sub[v] = (ux + (idx // 2) * 1.2, uy + sign * ((uh + vh) * 0.5 + 0.58))
                    placed.add(v)
                    q.append(v)
        for r in sorted(comp):
            if r not in placed:
                sub[r] = (x + 1.5, 0.0)
                x += 1.6
        sub = resolve_overlaps(sub, sizes, pad=0.26)
        min_y = min(cy - sizes[r][1] * 0.5 for r, (_, cy) in sub.items())
        max_y = max(cy + sizes[r][1] * 0.5 for r, (_, cy) in sub.items())
        shift_y = y_cursor - min_y
        for r, (rx, ry) in sub.items():
            coords[r] = (rx, ry + shift_y)
        y_cursor += (max_y - min_y) + 1.4

    return resolve_overlaps(coords, sizes, pad=0.26)


def layout_core(
    rooms: list[str],
    adj: dict[str, list[str]],
    sizes: dict[str, tuple[float, float]],
) -> dict[str, tuple[float, float]]:
    """Lay out CORE using its iconic symmetrical diamond/cross-grid topology."""
    # Canonical grid slots (col, row) matching CORE's actual in-game cardinal directions.
    grid: dict[str, tuple[float, float]] = {
        "room_fire_core1": (0.0, 5.5),
        "room_fire_core2": (1.6, 5.5),
        "room_fire_core3": (0.0, 4.3),
        "room_fire_core4": (0.0, 3.1),
        "room_fire_core5": (0.0, 1.9),
        "room_fire_core_freebattle": (-2.0, 1.9),
        "room_fire_core_laserfun": (2.0, 1.9),
        "room_fire_core_branch": (4.0, 1.9),
        "room_fire_core_bottomleft": (2.6, 0.6),
        "room_fire_core_center": (4.0, 0.6),
        "room_fire_core_bottomright": (5.4, 0.6),
        "room_fire_core_left": (2.2, -0.7),
        "room_fire_shootguy_5": (0.4, -0.7),
        "room_fire_core_right": (5.8, -0.7),
        "room_fire_core_topleft": (2.4, -2.0),
        "room_fire_core_treasureleft": (0.6, -2.0),
        "room_fire_core_top": (4.0, -2.0),
        "room_fire_core_warrior": (4.0, -3.3),
        "room_fire_core_topright": (5.6, -2.0),
        "room_fire_core_treasureright": (7.4, -2.0),
        "room_fire_core_bridge": (7.6, -0.7),
        "room_fire_core_premett": (9.4, -0.7),
        "room_fire_core_metttest": (9.4, -2.1),
        "room_fire_core_final": (9.4, -3.5),
    }
    scale = 1.45
    coords: dict[str, tuple[float, float]] = {}
    extra_x = 0.0
    for r in sorted(rooms):
        if r in grid:
            gx, gy = grid[r]
            coords[r] = (gx * scale, gy * scale)
        else:
            coords[r] = (extra_x, 9.5)
            extra_x += 2.0
    return resolve_overlaps(coords, sizes, pad=0.28)


def resolve_overlaps(
    coords: dict[str, tuple[float, float]],
    sizes: dict[str, tuple[float, float]],
    pad: float = 0.25,
    iterations: int = 80,
) -> dict[str, tuple[float, float]]:
    """Deterministically push any overlapping room bounding boxes apart."""
    keys = sorted(coords.keys())
    pos = {k: [coords[k][0], coords[k][1]] for k in keys}
    for _ in range(iterations):
        moved = False
        for i in range(len(keys)):
            a = keys[i]
            aw, ah = sizes[a]
            ax, ay = pos[a]
            for j in range(i + 1, len(keys)):
                b = keys[j]
                bw, bh = sizes[b]
                bx, by = pos[b]
                dx = bx - ax
                dy = by - ay
                ox = (aw + bw) * 0.5 + pad - abs(dx)
                oy = (ah + bh) * 0.5 + pad - abs(dy)
                if ox > 0 and oy > 0:
                    moved = True
                    if ox < oy:
                        push = ox * 0.52
                        s = 1.0 if dx >= 0 else -1.0
                        pos[a][0] -= s * push
                        pos[b][0] += s * push
                    else:
                        push = oy * 0.52
                        s = 1.0 if dy >= 0 else -1.0
                        pos[a][1] -= s * push
                        pos[b][1] += s * push
        if not moved:
            break
    return {k: (round(v[0], 3), round(v[1], 3)) for k, v in pos.items()}


def normalize_area(
    coords: dict[str, tuple[float, float]],
    sizes: dict[str, tuple[float, float]],
) -> tuple[dict[str, tuple[float, float]], float, float]:
    """Shift an area so its bounding box starts at (0, 0) and return (coords, width, height)."""
    min_x = min(cx - sizes[r][0] * 0.5 for r, (cx, _) in coords.items())
    min_y = min(cy - sizes[r][1] * 0.5 for r, (_, cy) in coords.items())
    max_x = max(cx + sizes[r][0] * 0.5 for r, (cx, _) in coords.items())
    max_y = max(cy + sizes[r][1] * 0.5 for r, (_, cy) in coords.items())
    shifted = {r: (round(cx - min_x, 3), round(cy - min_y, 3)) for r, (cx, cy) in coords.items()}
    return shifted, round(max_x - min_x, 3), round(max_y - min_y, 3)


def build_geometry(raw_rooms: dict[str, Any]) -> dict[str, Any]:
    _, locations_mod, er_data = load_world_tables()

    # Build adjacency graph from er_data.portal_mapping + canonical story/elevator edges.
    adj: dict[str, list[str]] = collections.defaultdict(list)
    edges_seen: set[tuple[str, str]] = set()
    edge_list: list[dict[str, str]] = []

    def add_edge(a: str, b: str, kind: str) -> None:
        if a == b or not a.startswith("room_") or not b.startswith("room_"):
            return
        pair = (min(a, b), max(a, b))
        if pair in edges_seen:
            return
        edges_seen.add(pair)
        adj[a].append(b)
        adj[b].append(a)
        edge_list.append({"a": a, "b": b, "kind": kind})

    for p in er_data.portal_mapping:
        a, b = p.scene(), p.destination_scene()
        kind = "hub" if ("room_area1" in (a, b)) else "portal"
        add_edge(a, b, kind)
    for a, b, kind in EXTRA_EDGES:
        add_edge(a, b, kind)

    for k in adj:
        adj[k].sort()

    # Count static checks per game scene
    checks_per_room: dict[str, int] = collections.Counter()
    excl = locations_mod.exclusion_table
    for name, data in locations_mod.advancement_table.items():
        if data.id is None or name.startswith("Hub Shop ") or name.startswith("Approach Door "):
            continue
        if name in excl["NoSpare"] or name in excl["NoKills"] or name in excl["NoLove"] or name in excl["NoStats"]:
            continue
        region = data.er_region
        scene = er_data.undertale_er_regions[region].game_scene if region in er_data.undertale_er_regions else region
        checks_per_room[scene] += 1

    # Group real rooms by area
    area_rooms: dict[str, list[str]] = collections.defaultdict(list)
    sizes: dict[str, tuple[float, float]] = {}
    for region in er_data.undertale_er_regions.values():
        scene = region.game_scene
        if not scene.startswith("room_") or scene not in raw_rooms:
            continue
        if scene in sizes:
            continue
        area_id = er_data.classify_room_area(scene)
        if area_id == "global":
            continue
        area_rooms[area_id].append(scene)
        r = raw_rooms[scene]
        sizes[scene] = room_box_size(int(r["width"]), int(r["height"]))

    for area_id in area_rooms:
        area_rooms[area_id].sort()

    # Lay out each area in its own local coordinates
    local_areas: dict[str, tuple[dict[str, tuple[float, float]], float, float]] = {}
    for area_id in ("hub", "ruins", "snowdin", "waterfall", "hotland", "core", "new_home"):
        rooms = area_rooms[area_id]
        if area_id == "hub":
            coords = {"room_area1": (0.0, 0.0)}
        elif area_id == "hotland":
            coords = layout_hotland(rooms, adj, sizes, raw_rooms)
        elif area_id == "core":
            coords = layout_core(rooms, adj, sizes)
        elif area_id in ("ruins", "snowdin"):
            coords = layout_linear_area(area_id, rooms, adj, sizes, raw_rooms, max_row_w=24.0)
        elif area_id == "waterfall":
            coords = layout_linear_area(area_id, rooms, adj, sizes, raw_rooms, max_row_w=28.0)
        else:
            coords = layout_linear_area(area_id, rooms, adj, sizes, raw_rooms, max_row_w=20.0)
        local_areas[area_id] = normalize_area(coords, sizes)

    # Pack the 7 areas into a clean 2-row Underground Atlas with Hub on the left:
    #   [ HUB ]  [ RUINS ]     [ SNOWDIN ]   [ WATERFALL ]
    #            [ HOTLAND ]   [ CORE ]      [ NEW HOME  ]
    gap_x = 3.2
    gap_y = 4.2

    hub_w, hub_h = local_areas["hub"][1], local_areas["hub"][2]
    ruins_w, ruins_h = local_areas["ruins"][1], local_areas["ruins"][2]
    snow_w, snow_h = local_areas["snowdin"][1], local_areas["snowdin"][2]
    water_w, water_h = local_areas["waterfall"][1], local_areas["waterfall"][2]
    hot_w, hot_h = local_areas["hotland"][1], local_areas["hotland"][2]
    core_w, core_h = local_areas["core"][1], local_areas["core"][2]
    home_w, home_h = local_areas["new_home"][1], local_areas["new_home"][2]

    top_h = max(ruins_h, snow_h, water_h)
    bot_h = max(hot_h, core_h, home_h)
    left_x = hub_w + gap_x + 1.2

    area_origins: dict[str, tuple[float, float]] = {
        "hub": (0.0, (top_h + gap_y + bot_h - hub_h) * 0.42),
        "ruins": (left_x, (top_h - ruins_h) * 0.5),
        "snowdin": (left_x + ruins_w + gap_x, (top_h - snow_h) * 0.5),
        "waterfall": (left_x + ruins_w + gap_x + snow_w + gap_x, (top_h - water_h) * 0.5),
        "hotland": (left_x, top_h + gap_y + (bot_h - hot_h) * 0.5),
        "core": (left_x + hot_w + gap_x, top_h + gap_y + (bot_h - core_h) * 0.5),
        "new_home": (left_x + hot_w + gap_x + core_w + gap_x, top_h + gap_y + (bot_h - home_h) * 0.5),
    }

    rooms_out: dict[str, dict[str, Any]] = {}
    areas_out: dict[str, dict[str, Any]] = {}

    for area_id, (ox, oy) in area_origins.items():
        local_coords, aw, ah = local_areas[area_id]
        areas_out[area_id] = {
            "name": AREA_TITLES[area_id],
            "x": round(ox, 3),
            "y": round(oy, 3),
            "w": aw,
            "h": ah,
            "cx": round(ox + aw * 0.5, 3),
            "cy": round(oy + ah * 0.5, 3),
            "room_count": len(local_coords),
        }
        for r, (lx, ly) in local_coords.items():
            w, h = sizes[r]
            raw = raw_rooms[r]
            rooms_out[r] = {
                "area": area_id,
                "x": round(ox + lx, 3),
                "y": round(oy + ly, 3),
                "w": w,
                "h": h,
                "pixel_w": int(raw["width"]),
                "pixel_h": int(raw["height"]),
                "savepoint": bool(raw.get("savepoints")),
                "door_count": len(raw.get("doors", [])),
                "checks": checks_per_room.get(r, 0),
            }

    total_w = max(a["x"] + a["w"] for a in areas_out.values())
    total_h = max(a["y"] + a["h"] for a in areas_out.values())

    return {
        "source": "UNDERTALE Steam data.win + apworld/undertale_beta/er_data.py",
        "bounds": {"width": round(total_w, 3), "height": round(total_h, 3)},
        "areas": areas_out,
        "rooms": dict(sorted(rooms_out.items())),
        "edges": edge_list,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data-win", type=Path, default=STEAM_DATA_WIN)
    ap.add_argument("--utmt", type=Path, default=UTMT_CLI)
    ap.add_argument("--raw-rooms", type=Path, default=None, help="Use an existing raw_rooms.json instead of running UTMT")
    ap.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = ap.parse_args()

    if args.raw_rooms:
        raw_rooms = json.loads(args.raw_rooms.read_text(encoding="utf-8"))
    else:
        raw_path = ROOT / "local" / "build" / "raw_rooms.json"
        raw_rooms = dump_raw_rooms(args.data_win, args.utmt, raw_path)

    geom = build_geometry(raw_rooms)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    rendered = json.dumps(geom, indent=2) + "\n"
    args.output.write_text(rendered, encoding="utf-8", newline="\n")
    print(
        f"Wrote {args.output} ({len(geom['rooms'])} rooms, {len(geom['edges'])} edges, "
        f"bounds {geom['bounds']['width']}x{geom['bounds']['height']})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
