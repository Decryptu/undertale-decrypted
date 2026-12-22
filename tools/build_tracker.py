"""Build, sync, and validate the Undertale Decrypted PopTracker pack.

Usage:
    python tools/build_tracker.py --sync           # sync generated files & pixel assets in tracker/
    python tools/build_tracker.py --check          # verify tracker/ is in sync and valid
    python tools/build_tracker.py [output.zip]     # build dist/undertale_beta_poptracker.zip
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import struct
import sys
import types
import zipfile
import zlib
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
WORLD = ROOT / "apworld" / "undertale_beta"
TRACKER = ROOT / "tracker"
DEFAULT_OUT = ROOT / "dist" / "undertale_beta_poptracker.zip"
ZIP_TIME = (2026, 1, 1, 0, 0, 0)

# ---------------------------------------------------------------------------
# Load world tables without requiring a full Archipelago checkout
# ---------------------------------------------------------------------------


def load_world_tables():
    """Import Items, Locations, and er_data from apworld/undertale_beta."""
    if "BaseClasses" not in sys.modules:
        bc = types.ModuleType("BaseClasses")

        class _StubItem:
            pass

        class _StubLocation:
            pass

        class _StubClassification:
            progression = "progression"
            progression_skip_balancing = "progression_skip_balancing"
            useful = "useful"
            filler = "filler"
            trap = "trap"

        bc.Item = _StubItem  # type: ignore[attr-defined]
        bc.Location = _StubLocation  # type: ignore[attr-defined]
        bc.ItemClassification = _StubClassification  # type: ignore[attr-defined]
        sys.modules["BaseClasses"] = bc

    pkg_name = "_utd_world"
    if pkg_name not in sys.modules:
        pkg = types.ModuleType(pkg_name)
        pkg.__path__ = [str(WORLD)]
        sys.modules[pkg_name] = pkg

    def _load(mod_name: str):
        full = f"{pkg_name}.{mod_name}"
        if full in sys.modules:
            return sys.modules[full]
        spec = importlib.util.spec_from_file_location(full, WORLD / f"{mod_name}.py")
        assert spec and spec.loader
        mod = importlib.util.module_from_spec(spec)
        sys.modules[full] = mod
        spec.loader.exec_module(mod)
        return mod

    er_data = _load("er_data")
    items = _load("Items")
    locations = _load("Locations")
    return items, locations, er_data


# ---------------------------------------------------------------------------
# Area classification shared by PopTracker and site location data
# ---------------------------------------------------------------------------

AREAS = [
    ("hub", "Hub", (95, 115)),
    ("ruins", "Ruins", (255, 115)),
    ("snowdin", "Snowdin", (445, 115)),
    ("waterfall", "Waterfall", (645, 115)),
    ("hotland", "Hotland", (255, 315)),
    ("core", "CORE", (500, 315)),
    ("new_home", "New Home", (745, 315)),
    ("global", "Global", (480, 475)),
]

def classify_room_area(room: str, loc_name: str = "") -> str:
    _, _, er_data = load_world_tables()
    return er_data.classify_room_area(room, loc_name)


# ---------------------------------------------------------------------------
# PopTracker locations + mappings generation
# ---------------------------------------------------------------------------

# Pin groups: (area_id, group_name, x, y, access_rules, visibility_rules, location_names)
# Every non-door, non-hub-shop, non-sanity, non-stat location from Locations.py is placed here.
PIN_GROUPS: list[dict[str, Any]] = [
    # Hub
    {
        "area": "Hub",
        "name": "Hub Shop",
        "x": 95,
        "y": 145,
        "access_rules": [],
        "visibility_rules": [],
        "dynamic": "hub_shop",
    },
    # Ruins
    {
        "area": "Ruins",
        "name": "Candy Bowl & Bake Sale",
        "x": 205,
        "y": 110,
        "access_rules": ["ruins_key"],
        "locs": [
            "Monster Candy Bowl 1",
            "Monster Candy Bowl 2",
            "Monster Candy Bowl 3",
            "Monster Candy Bowl 4",
            "Left Spider Bake Sale",
            "Right Spider Bake Sale",
        ],
    },
    {
        "area": "Ruins",
        "name": "Ruins Equipment & Bonus",
        "x": 270,
        "y": 110,
        "access_rules": ["ruins_key"],
        "locs": [
            "Faded Ribbon",
            "Toy Knife",
            "Ruins Invisible Crack Maze",
            "Ruins Colored Lever Fall Room",
        ],
    },
    {
        "area": "Ruins",
        "name": "Toriel's Home",
        "x": 325,
        "y": 110,
        "access_rules": ["ruins_key"],
        "locs": [
            "B.Scotch Pie",
            "Ruins Toriel's Room",
            "Ruins Toriel's Kitchen",
            "Toriel Fight",
        ],
    },
    {
        "area": "Ruins",
        "name": "Ruins Spares & Kills",
        "x": 265,
        "y": 165,
        "access_rules": ["ruins_key"],
        "dynamic": "ruins_grind",
    },
    # Snowdin
    {
        "area": "Snowdin",
        "name": "Snowdin Forest",
        "x": 405,
        "y": 110,
        "access_rules": ["snowdin_key"],
        "locs": [
            "Snowman Piece",
            "Snowman Piece 2",
            "Snowman Piece 3",
            "Nicecream Snowdin",
            "Snowdin Forest Fishing Rod",
            "Snowdin Forest Dog Smell Rating Station",
            "Snowdin Forest Sliding Puzzle Fall Room",
            "Snowdin Forest Mysterious Door",
        ],
    },
    {
        "area": "Snowdin",
        "name": "Snowdin Town & Shop",
        "x": 470,
        "y": 110,
        "access_rules": ["snowdin_key"],
        "locs": [
            "Snowdin Shop 1",
            "Snowdin Shop 2",
            "Snowdin Shop 3",
            "Snowdin Shop 4",
            "Snowdin Town Near Icewolf",
            "Snowdin Town Inn",
            "Snowdin Town Grillby's",
            "Snowdin Town Librarby",
        ],
    },
    {
        "area": "Snowdin",
        "name": "Papyrus & Hangout",
        "x": 525,
        "y": 110,
        "access_rules": ["snowdin_key"],
        "locs": [
            "Papyrus Fight",
            "Papyrus Hangout",
            "Undyne Letter",
        ],
    },
    {
        "area": "Snowdin",
        "name": "Snowdin Spares & Kills",
        "x": 465,
        "y": 165,
        "access_rules": ["snowdin_key"],
        "dynamic": "snowdin_grind",
    },
    # Waterfall
    {
        "area": "Waterfall",
        "name": "Waterfall Path & Nicecream",
        "x": 615,
        "y": 110,
        "access_rules": ["waterfall_key"],
        "locs": [
            "Waterfall On Rock Waterfall Bridge",
            "Hidden Tutu",
            "Quiche Bench",
            "Nicecream Waterfall",
            "Free Nicecream",
            "Punch Card",
            "Ballet Shoes",
            "Waterfall Piano Puzzle",
            "Deploy Dog at Artifact",
        ],
    },
    {
        "area": "Waterfall",
        "name": "Blook Acres & Shops",
        "x": 695,
        "y": 110,
        "access_rules": ["waterfall_key"],
        "locs": [
            "Astronaut Food 1",
            "Astronaut Food 2",
            "Waterfall Napstablook's House",
            "Waterfall At Snail Farm",
            "Hapstablook Diary 1",
            "Hapstablook Diary 2",
            "Hapstablook Diary 3",
            "Hapstablook Diary 4",
            "Hapstablook Diary 5",
            "Hapstablook Diary 6",
            "Gerson Shop 1",
            "Gerson Shop 2",
            "Gerson Shop 3",
            "Gerson Shop 4",
            "Temmie Shop 1",
            "Temmie Shop 2",
            "Temmie Shop 3",
            "Temmie Shop 4",
        ],
    },
    {
        "area": "Waterfall",
        "name": "Undyne Arena & Yard",
        "x": 775,
        "y": 110,
        "access_rules": ["waterfall_key"],
        "locs": [
            "Undyne Fight",
            "Undyne Cook-off",
        ],
    },
    {
        "area": "Waterfall",
        "name": "Waterfall Spares & Kills",
        "x": 695,
        "y": 165,
        "access_rules": ["waterfall_key"],
        "dynamic": "waterfall_grind",
    },
    # Hotland
    {
        "area": "Hotland",
        "name": "Alphys's Lab & True Lab",
        "x": 165,
        "y": 310,
        "access_rules": ["hotland_key"],
        "locs": [
            "Instant Noodles",
            "Hotland Upper Lab Room",
            "Alphys Date",
            "Popato Chisps Machine",
        ],
    },
    {
        "area": "Hotland",
        "name": "Hotland Floors",
        "x": 245,
        "y": 310,
        "access_rules": ["hotland_key"],
        "locs": [
            "Burnt Pan",
            "Stained Apron",
            "Sans Hot Dog Sale 1",
            "Sans Hot Cat Sale",
            "Sans Hot Dog Sale 2",
            "Sans Hot Dog Sale 3",
            "Sans Hot Dog Sale 4",
        ],
    },
    {
        "area": "Hotland",
        "name": "MTT Resort & Shops",
        "x": 330,
        "y": 310,
        "access_rules": ["hotland_key"],
        "locs": [
            "Hotel Door Hush Puppy",
            "Hotland At Resort Doors",
            "Hotland Resort Restaurant",
            "Bratty Catty Shop 1",
            "Bratty Catty Shop 2",
            "Bratty Catty Shop 3",
            "Bratty Catty Shop 4",
            "Burgerpants Shop 1",
            "Burgerpants Shop 2",
            "Burgerpants Shop 3",
            "Burgerpants Shop 4",
        ],
    },
    {
        "area": "Hotland",
        "name": "Hotland Spares & Kills",
        "x": 245,
        "y": 365,
        "access_rules": ["hotland_key"],
        "dynamic": "hotland_grind",
    },
    # CORE
    {
        "area": "CORE",
        "name": "CORE Rooms & Mettaton",
        "x": 500,
        "y": 325,
        "access_rules": ["hotland_key"],
        "locs": [
            "Core Room Right Of Elevator",
            "Core Alphys 'Other Way' Encounter Room",
            "Core Top-Left Trash Can",
            "Mettaton Fight",
        ],
    },
    # New Home
    {
        "area": "New Home",
        "name": "New Home & Castle",
        "x": 745,
        "y": 325,
        "access_rules": [],
        "locs": [
            "Left New Home Key",
            "Right New Home Key",
            "New Home Present 1",
            "New Home Present 2",
            "New Home Asgore's Room",
            "New Home At Coffins",
        ],
    },
    # Global LOVE & Stats
    {
        "area": "Global",
        "name": "LOVE & Stat Milestones",
        "x": 480,
        "y": 475,
        "access_rules": [],
        "dynamic": "love_stats",
    },
]


EXTRA_CHECK_AREAS = [
    ("hub", "Hub", []),
    ("ruins", "Ruins", ["ruins_key"]),
    ("snowdin", "Snowdin", ["snowdin_key"]),
    ("waterfall", "Waterfall", ["waterfall_key"]),
    ("hotland", "Hotland", ["hotland_key"]),
    ("core", "CORE", ["hotland_key"]),
    ("new_home", "New Home", []),
]
PIN_GROUPS.extend(
    {"area": name, "name": f"{name} SAVE Points, Encounters & Visits", "access_rules": access,
     "dynamic": "extra", "area_id": area_id}
    for area_id, name, access in EXTRA_CHECK_AREAS
)


def section_rules(loc_name: str, exclusion_table: dict[str, set[str]]) -> tuple[list[str], list[str]]:
    """Return (access_rules, visibility_rules) for a single location section."""
    access: list[str] = []
    vis: list[str] = []

    if loc_name in exclusion_table["ChestLocations"]:
        vis.append("$bonus_enabled")

    if loc_name == "Deploy Dog at Artifact":
        vis.append("$dog_residue_rando")

    # Route exclusions
    in_neutral = loc_name not in exclusion_table["neutral"]
    in_pacifist = loc_name not in exclusion_table["pacifist"]
    in_genocide = loc_name not in exclusion_table["genocide"]
    if not in_neutral and not in_genocide and in_pacifist:
        vis.append("$is_pacifist_route")
    elif not in_neutral and not in_pacifist and in_genocide:
        vis.append("$is_genocide_route")
    elif not in_genocide and in_neutral and in_pacifist:
        vis.append("$is_not_genocide")

    # Specific item/progression access rules
    if loc_name == "Papyrus Fight":
        access.append("$can_clear_papyrus")
    elif loc_name == "Papyrus Hangout":
        access.append("$can_papyrus_date")
    elif loc_name == "Undyne Fight":
        access.append("$can_clear_undyne")
    elif loc_name == "Undyne Cook-off":
        access.append("$can_undyne_date")
    elif loc_name == "Undyne Letter":
        access.append("$can_undyne_date")
    elif loc_name == "Alphys Date":
        access.append("$can_alphys_date")
    elif loc_name == "Popato Chisps Machine":
        access.append("$can_true_lab")
    elif loc_name == "Mettaton Fight":
        access.append("$can_clear_mettaton")
    elif loc_name.startswith("Hapstablook Diary"):
        access.append("mystery_key")
    elif loc_name in (
        "Snowdin Shop 1", "Snowdin Shop 2", "Snowdin Shop 3", "Snowdin Shop 4",
        "Gerson Shop 1", "Gerson Shop 2", "Gerson Shop 3", "Gerson Shop 4",
        "Temmie Shop 1", "Temmie Shop 2", "Temmie Shop 3", "Temmie Shop 4",
        "Bratty Catty Shop 1", "Bratty Catty Shop 2", "Bratty Catty Shop 3", "Bratty Catty Shop 4",
        "Burgerpants Shop 1", "Burgerpants Shop 2", "Burgerpants Shop 3", "Burgerpants Shop 4",
    ):
        access.append("$has_infinite_gold")
    elif loc_name in ("New Home Present 1", "New Home Present 2", "New Home Asgore's Room", "New Home At Coffins"):
        access.append("$has_home_keys")

    return access, vis


MAPS_DIR = ROOT / "site" / "assets" / "maps"
MAPS_META_PATH = MAPS_DIR / "maps_meta.json"
MAPS_PNG_PATH = MAPS_DIR / "underground.png"


def _load_maps_meta() -> dict[str, Any]:
    return json.loads(MAPS_META_PATH.read_text(encoding="utf-8"))


def _resolve_group_coords(group: dict[str, Any], adv: dict[str, Any], er_data: Any, meta: dict[str, Any]) -> tuple[int, int]:
    """Compute exact (x, y) on the 2048x1160 room atlas from maps_meta.json."""
    rooms = meta["rooms"]
    areas = meta["areas"]
    dyn = group.get("dynamic")
    if dyn == "hub_shop":
        r = rooms["room_area1"]
        return round(r["x"]), round(r["y"])
    if dyn == "extra":
        a = areas[group["area_id"]]
        return round(a["x"] + 22), round(a["y"] + a["h"] - 14)
    if dyn == "love_stats":
        return round(meta["projection"]["width"] * 0.5), meta["projection"]["height"] - 42
    if dyn and dyn.endswith("_grind"):
        area_id = dyn.removesuffix("_grind")
        a = areas[area_id]
        return round(a["x"] + a["w"] - 22), round(a["y"] + a["h"] - 14)

    pts: list[tuple[float, float]] = []
    for loc_name in group.get("locs", []):
        data = adv[loc_name]
        region = data.er_region
        scene = er_data.undertale_er_regions[region].game_scene if region in er_data.undertale_er_regions else region
        if scene in rooms:
            pts.append((rooms[scene]["x"], rooms[scene]["y"]))
    if pts:
        cx = sum(p[0] for p in pts) / len(pts)
        cy = sum(p[1] for p in pts) / len(pts)
        return round(cx), round(cy)
    area_key = group["area"].lower().replace(" ", "_")
    if area_key in areas:
        a = areas[area_key]
        return round(a["cx"]), round(a["cy"])
    return group["x"], group["y"]


ROUTE_LABELS = {
    "$is_pacifist_route": "Pacifist only", "$is_genocide_route": "Genocide only", "$is_not_genocide": "not Genocide",
}


def extra_sections(group: dict[str, Any], locations_mod, er_data: Any, loc_mapping: dict[int, list[str]]) -> list[dict[str, Any]]:
    """One section per SAVE point and mini-boss; monsters and visits are counted together, by route."""
    adv, excl = locations_mod.advancement_table, locations_mod.exclusion_table
    sections: dict[str, dict[str, Any]] = {}
    for name, data in adv.items():
        kind = (
            "$save_points_enabled" if name in locations_mod.SAVE_POINT_LOCATIONS
            else "$mini_bosses_enabled" if name in locations_mod.MINI_BOSS_LOCATIONS
            else "$monsters_enabled" if name in locations_mod.MONSTER_LOCATIONS
            else "$landmarks_enabled" if name in locations_mod.LANDMARK_LOCATIONS
            else "$all_rooms_enabled" if name in locations_mod.VISIT_LOCATIONS
            else None
        )
        if kind is None:
            continue
        region = data.er_region
        scene = er_data.undertale_er_regions[region].game_scene if region in er_data.undertale_er_regions else region
        if classify_room_area(scene, name) != group["area_id"]:
            continue
        _, vis = section_rules(name, excl)
        section_name = name
        if name in locations_mod.VISIT_LOCATIONS:
            section_name = "Landmark Visits" if kind == "$landmarks_enabled" else "Other Room Visits"
            if vis:
                section_name += f" ({ROUTE_LABELS[vis[0]]})"
        elif name in locations_mod.MONSTER_LOCATIONS:
            section_name = "Gyftrot (Monster Randomization)" if name == "Meet Gyftrot" else "Monsters"
        section = sections.setdefault(section_name, {"name": section_name, "item_count": 0})
        section["item_count"] += 1
        # Rules inside one string must all hold; separate strings are alternatives.
        section["visibility_rules"] = [", ".join([kind, *vis])]
        if name == "Muffet Encounter":
            section["access_rules"] = ["$can_meet_muffet"]
        loc_mapping[data.id] = [f"@{group['area']}/{group['name']}/{section_name}"]
    return list(sections.values())


def build_locations_and_mapping(locations_mod) -> tuple[list[dict[str, Any]], dict[int, list[str]]]:
    _, _, er_data = load_world_tables()
    meta = _load_maps_meta()
    adv = locations_mod.advancement_table
    excl = locations_mod.exclusion_table

    areas_out: list[dict[str, Any]] = []
    area_map: dict[str, dict[str, Any]] = {}
    loc_mapping: dict[int, list[str]] = {}

    for group in PIN_GROUPS:
        area_name = group["area"]
        if area_name not in area_map:
            area_obj = {"name": area_name, "children": []}
            area_map[area_name] = area_obj
            areas_out.append(area_obj)

        gx, gy = _resolve_group_coords(group, adv, er_data, meta)
        node: dict[str, Any] = {
            "name": group["name"],
            "access_rules": group.get("access_rules", []),
            "map_locations": [{"map": "Underground", "x": gx, "y": gy}],
            "sections": [],
        }
        if group.get("visibility_rules"):
            node["visibility_rules"] = group["visibility_rules"]

        dyn = group.get("dynamic")
        if dyn == "hub_shop":
            sec = {"name": "Hub Shop", "chest_unopened_img": "images/items/opt_bonus.png", "item_count": 20}
            node["sections"].append(sec)
            path = f"@{area_name}/{group['name']}/Hub Shop"
            for i in range(1, 501):
                name = f"Hub Shop {i}"
                if name in adv and adv[name].id is not None:
                    loc_mapping[adv[name].id] = [path]
        elif dyn and dyn.endswith("_grind"):
            prefix = dyn.removesuffix("_grind").title()
            spare_sec = {
                "name": f"{prefix} Spares",
                "item_count": 10,
                "visibility_rules": ["$spare_sanity_enabled"],
            }
            kill_sec = {
                "name": f"{prefix} Kills",
                "item_count": 20,
                "visibility_rules": ["$kill_sanity_enabled"],
            }
            node["sections"].extend([spare_sec, kill_sec])
            spare_path = f"@{area_name}/{group['name']}/{prefix} Spares"
            kill_path = f"@{area_name}/{group['name']}/{prefix} Kills"
            for i in range(1, 101):
                sname = f"{prefix} Spare {i}"
                kname = f"{prefix} Kill {i}"
                if sname in adv and adv[sname].id is not None:
                    loc_mapping[adv[sname].id] = [spare_path]
                if kname in adv and adv[kname].id is not None:
                    loc_mapping[adv[kname].id] = [kill_path]
        elif dyn == "extra":
            node["sections"] = extra_sections(group, locations_mod, er_data, loc_mapping)
        elif dyn == "love_stats":
            love_sec = {"name": "LOVE Milestones", "item_count": 19, "visibility_rules": ["$rando_love_enabled"]}
            atk_sec = {"name": "ATK Milestones", "item_count": 19, "visibility_rules": ["$rando_stats_enabled"]}
            def_sec = {"name": "DEF Milestones", "item_count": 5, "visibility_rules": ["$rando_stats_enabled"]}
            hp_sec = {"name": "HP Milestones", "item_count": 19, "visibility_rules": ["$rando_stats_enabled"]}
            node["sections"].extend([love_sec, atk_sec, def_sec, hp_sec])
            for name, data in adv.items():
                if data.id is None:
                    continue
                if name.startswith("LOVE "):
                    loc_mapping[data.id] = [f"@{area_name}/{group['name']}/LOVE Milestones"]
                elif name.startswith("ATK "):
                    loc_mapping[data.id] = [f"@{area_name}/{group['name']}/ATK Milestones"]
                elif name.startswith("DEF "):
                    loc_mapping[data.id] = [f"@{area_name}/{group['name']}/DEF Milestones"]
                elif name.startswith("HP "):
                    loc_mapping[data.id] = [f"@{area_name}/{group['name']}/HP Milestones"]
        else:
            for loc_name in group["locs"]:
                assert loc_name in adv, f"Unknown location in PIN_GROUPS: {loc_name}"
                acc, vis = section_rules(loc_name, excl)
                sec: dict[str, Any] = {"name": loc_name}
                if acc:
                    sec["access_rules"] = acc
                if vis:
                    sec["visibility_rules"] = vis
                node["sections"].append(sec)
                loc_id = adv[loc_name].id
                assert loc_id is not None
                loc_mapping[loc_id] = [f"@{area_name}/{group['name']}/{loc_name}"]

        area_map[area_name]["children"].append(node)

    return areas_out, loc_mapping


ITEM_CODE_MAP: dict[str, tuple[str, str]] = {
    "Ruins Key": ("ruins_key", "toggle"),
    "Snowdin Key": ("snowdin_key", "toggle"),
    "Waterfall Key": ("waterfall_key", "toggle"),
    "Hotland Key": ("hotland_key", "toggle"),
    "Left Home Key": ("left_home_key", "toggle"),
    "Right Home Key": ("right_home_key", "toggle"),
    "Key Piece": ("key_piece", "consumable"),
    "ITEM": ("item_button", "toggle"),
    "Jump": ("jump", "toggle"),
    "Yellow Bullets": ("yellow_bullets", "toggle"),
    "Loose Strings": ("loose_strings", "toggle"),
    "Spear Shield": ("spear_shield", "toggle"),
    "Complete Skeleton": ("complete_skeleton", "toggle"),
    "Fish": ("fish", "toggle"),
    "Undyne Letter": ("undyne_letter", "toggle"),
    "DT Extractor": ("dt_extractor", "toggle"),
    "Mystery Key": ("mystery_key", "toggle"),
    "Dog Residue": ("dog_residue", "toggle"),
    "Progressive Weapons": ("prog_weapons", "consumable"),
    "Progressive Armor": ("prog_armor", "consumable"),
    "Cloudy Glasses": ("cloudy_glasses", "toggle"),
    "Torn Notebook": ("torn_notebook", "toggle"),
    "temy armor": ("temy_armor", "toggle"),
    "LOVE": ("love", "consumable"),
    "HP Up": ("hp_up", "consumable"),
    "ATK Up": ("atk_up", "consumable"),
    "DEF Up": ("def_up", "consumable"),
    "Ruins Population Pack": ("pop_ruins", "consumable"),
    "Snowdin Population Pack": ("pop_snowdin", "consumable"),
    "Waterfall Population Pack": ("pop_waterfall", "consumable"),
    "Hotland Population Pack": ("pop_hotland", "consumable"),
    "Ruins Spare": ("spare_ruins", "consumable"),
    "Snowdin Spare": ("spare_snowdin", "consumable"),
    "Waterfall Spare": ("spare_waterfall", "consumable"),
    "Hotland Spare": ("spare_hotland", "consumable"),
}


def build_item_mapping_lua(items_mod) -> str:
    lines = [
        "-- Auto-generated from apworld/undertale_beta/Items.py by tools/build_tracker.py.",
        "ITEM_MAPPING = {",
    ]
    entries: list[tuple[int, str, str, str]] = []
    for name, data in items_mod.item_table.items():
        if data.code is None:
            continue
        if name in ITEM_CODE_MAP:
            code, kind = ITEM_CODE_MAP[name]
            entries.append((data.code, code, kind, name))
        elif name.startswith("Door Unlock - "):
            entries.append((data.code, "door_unlocks", "consumable", name))
    for item_id, code, kind, name in sorted(entries):
        safe_name = name.replace("--", "-")
        lines.append(f'    [{item_id}] = {{"{code}", "{kind}"}}, -- {safe_name}')
    lines.append("}")
    lines.append("")
    return "\n".join(lines)


def build_location_mapping_lua(loc_mapping: dict[int, list[str]]) -> str:
    lines = [
        "-- Auto-generated from apworld/undertale_beta/Locations.py by tools/build_tracker.py.",
        "LOCATION_MAPPING = {",
    ]
    for loc_id in sorted(loc_mapping):
        paths = ", ".join(f'"{p}"' for p in loc_mapping[loc_id])
        lines.append(f"    [{loc_id}] = {{{paths}}},")
    lines.append("}")
    lines.append("")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Pure-Python deterministic PNG generator (zero external dependencies)
# ---------------------------------------------------------------------------

RGBA = tuple[int, int, int, int]

BLACK: RGBA = (0, 0, 0, 255)
WHITE: RGBA = (255, 255, 255, 255)
DARK: RGBA = (20, 20, 24, 255)
BORDER: RGBA = (255, 255, 255, 255)
YELLOW: RGBA = (255, 255, 0, 255)
ORANGE: RGBA = (255, 127, 39, 255)
RED: RGBA = (255, 0, 0, 255)
BLUE: RGBA = (42, 123, 255, 255)
CYAN: RGBA = (66, 252, 255, 255)
GREEN: RGBA = (0, 200, 0, 255)
PURPLE: RGBA = (213, 53, 217, 255)
GRAY: RGBA = (140, 140, 150, 255)
DIM: RGBA = (55, 55, 65, 255)

FONT_5X7: dict[str, list[str]] = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".####", "#....", "#....", "#..##", "#...#", "#...#", ".####"],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": [".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "J": ["..###", "...#.", "...#.", "...#.", "#..#.", "#..#.", ".##.."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#...#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", ".#.#.", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#...#", "#.#.#", "##.##", "#...#"],
    "X": ["#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"],
    "Y": ["#...#", ".#.#.", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    "0": [".###.", "#..##", "#.#.#", "#.#.#", "##..#", "#...#", ".###."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "2": [".###.", "#...#", "....#", "..##.", ".#...", "#....", "#####"],
    "3": ["####.", "....#", "....#", ".###.", "....#", "....#", "####."],
    "4": ["#..#.", "#..#.", "#..#.", "#####", "...#.", "...#.", "...#."],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": [".###.", "#....", "####.", "#...#", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."],
    "+": [".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."],
    "-": [".....", ".....", ".....", "#####", ".....", ".....", "....."],
    "&": [".##..", "#..#.", ".##..", ".#.#.", "#..#.", "#..#.", ".##.#"],
    "/": ["....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."],
    " ": [".....", ".....", ".....", ".....", ".....", ".....", "....."],
}


def encode_png(width: int, height: int, pixels: bytearray) -> bytes:
    def chunk(ctype: bytes, data: bytes) -> bytes:
        body = ctype + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)

    raw = bytearray()
    stride = width * 4
    for y in range(height):
        raw.append(0)
        raw.extend(pixels[y * stride : (y + 1) * stride])

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", ihdr)
        + chunk(b"IDAT", zlib.compress(bytes(raw), level=9))
        + chunk(b"IEND", b"")
    )


class Canvas:
    def __init__(self, w: int, h: int, bg: RGBA = BLACK):
        self.w = w
        self.h = h
        self.buf = bytearray(bg) * (w * h)

    def px(self, x: int, y: int, color: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 4
            self.buf[i : i + 4] = bytes(color)

    def rect(self, x: int, y: int, w: int, h: int, fill: RGBA) -> None:
        for yy in range(max(0, y), min(self.h, y + h)):
            for xx in range(max(0, x), min(self.w, x + w)):
                self.px(xx, yy, fill)

    def frame(self, x: int, y: int, w: int, h: int, color: RGBA, thickness: int = 2) -> None:
        self.rect(x, y, w, thickness, color)
        self.rect(x, y + h - thickness, w, thickness, color)
        self.rect(x, y, thickness, h, color)
        self.rect(x + w - thickness, y, thickness, h, color)

    def text(self, x: int, y: int, msg: str, color: RGBA, scale: int = 1) -> None:
        cx = x
        for ch in msg.upper():
            glyph = FONT_5X7.get(ch, FONT_5X7[" "])
            for gy, row in enumerate(glyph):
                for gx, bit in enumerate(row):
                    if bit == "#":
                        self.rect(cx + gx * scale, y + gy * scale, scale, scale, color)
            cx += 6 * scale

    def text_centered(self, cx: int, y: int, msg: str, color: RGBA, scale: int = 1) -> None:
        tw = max(0, len(msg) * 6 * scale - scale)
        self.text(cx - tw // 2, y, msg, color, scale=scale)

    def soul(self, cx: int, cy: int, color: RGBA, scale: int = 2) -> None:
        pattern = [
            ".##.##.",
            "#######",
            "#######",
            ".#####.",
            "..###..",
            "...#...",
        ]
        x0 = cx - (7 * scale) // 2
        y0 = cy - (6 * scale) // 2
        for gy, row in enumerate(pattern):
            for gx, bit in enumerate(row):
                if bit == "#":
                    self.rect(x0 + gx * scale, y0 + gy * scale, scale, scale, color)

    def to_png(self) -> bytes:
        return encode_png(self.w, self.h, self.buf)


ICON_SPECS: dict[str, tuple[str, RGBA, str]] = {
    # (label, accent_color, motif)
    "ruins_key": ("RUI", PURPLE, "key"),
    "snowdin_key": ("SNO", CYAN, "key"),
    "waterfall_key": ("WAT", BLUE, "key"),
    "hotland_key": ("HOT", ORANGE, "key"),
    "left_home_key": ("LHK", YELLOW, "key"),
    "right_home_key": ("RHK", YELLOW, "key"),
    "key_piece": ("KP", YELLOW, "key"),
    "item_button": ("ITM", ORANGE, "soul"),
    "jump": ("JMP", BLUE, "soul"),
    "yellow_bullets": ("SHT", YELLOW, "soul"),
    "loose_strings": ("STR", PURPLE, "soul"),
    "spear_shield": ("SHD", GREEN, "soul"),
    "complete_skeleton": ("PAP", WHITE, "badge"),
    "fish": ("UND", BLUE, "badge"),
    "undyne_letter": ("LTR", RED, "badge"),
    "dt_extractor": ("DT", YELLOW, "badge"),
    "mystery_key": ("MYS", PURPLE, "key"),
    "dog_residue": ("DOG", WHITE, "badge"),
    "prog_weapons": ("WPN", ORANGE, "badge"),
    "prog_armor": ("ARM", CYAN, "badge"),
    "cloudy_glasses": ("GLS", CYAN, "badge"),
    "torn_notebook": ("NBK", PURPLE, "badge"),
    "temy_armor": ("TEM", YELLOW, "badge"),
    "love": ("LV", RED, "soul"),
    "hp_up": ("HP", YELLOW, "badge"),
    "atk_up": ("ATK", RED, "badge"),
    "def_up": ("DEF", CYAN, "badge"),
    "pop_ruins": ("RK", PURPLE, "badge"),
    "pop_snowdin": ("SK", CYAN, "badge"),
    "pop_waterfall": ("WK", BLUE, "badge"),
    "pop_hotland": ("HK", ORANGE, "badge"),
    "spare_ruins": ("RS", PURPLE, "badge"),
    "spare_snowdin": ("SS", CYAN, "badge"),
    "spare_waterfall": ("WS", BLUE, "badge"),
    "spare_hotland": ("HS", ORANGE, "badge"),
    "door_unlock": ("DR", GRAY, "key"),
    "route_neutral": ("NEU", WHITE, "soul"),
    "route_pacifist": ("PAC", YELLOW, "soul"),
    "route_genocide": ("GEN", RED, "soul"),
    "route_all": ("ALL", PURPLE, "soul"),
    "opt_key_hunt": ("KH", YELLOW, "badge"),
    "opt_bonus": ("BNS", GREEN, "badge"),
    "opt_dog_residue": ("DRZ", WHITE, "badge"),
    "opt_spare_sanity": ("SPR", GREEN, "badge"),
    "opt_kill_sanity": ("KIL", RED, "badge"),
    "opt_rando_love": ("RLV", RED, "badge"),
    "opt_rando_stats": ("RST", CYAN, "badge"),
    "opt_save_points": ("SAV", YELLOW, "badge"),
    "opt_mini_bosses": ("MIN", RED, "badge"),
    "opt_monsters": ("MON", ORANGE, "badge"),
    "opt_landmarks": ("LMK", CYAN, "badge"),
    "opt_all_rooms": ("RMS", BLUE, "badge"),
}


def render_icon(label: str, accent: RGBA, motif: str) -> bytes:
    c = Canvas(32, 32, DARK)
    c.frame(0, 0, 32, 32, accent, thickness=2)
    if motif == "soul":
        c.soul(16, 10, accent, scale=2)
        c.text_centered(16, 20, label, WHITE, scale=1)
    elif motif == "key":
        # Simple pixel key motif at top
        c.frame(8, 5, 8, 8, accent, thickness=2)
        c.rect(16, 8, 9, 2, accent)
        c.rect(20, 10, 2, 3, accent)
        c.rect(23, 10, 2, 3, accent)
        c.text_centered(16, 19, label, WHITE, scale=1)
    else:
        c.rect(4, 4, 24, 3, accent)
        c.text_centered(16, 13, label, WHITE, scale=1)
        c.rect(4, 25, 24, 3, accent)
    return c.to_png()


def render_underground_map() -> bytes:
    """Use the shared procedural Underground room atlas generated by tools/render_maps.py."""
    return MAPS_PNG_PATH.read_bytes()


# ---------------------------------------------------------------------------
# Sync, validate, and build
# ---------------------------------------------------------------------------


def generate_expected_files() -> dict[Path, bytes]:
    items_mod, locations_mod, _ = load_world_tables()
    version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()

    manifest = json.loads((TRACKER / "manifest.json").read_text(encoding="utf-8"))
    manifest["package_version"] = version

    locations_json, loc_mapping = build_locations_and_mapping(locations_mod)
    item_lua = build_item_mapping_lua(items_mod)
    loc_lua = build_location_mapping_lua(loc_mapping)

    files: dict[Path, bytes] = {
        TRACKER / "manifest.json": (json.dumps(manifest, indent=2) + "\n").encode("utf-8"),
        TRACKER / "locations" / "locations.json": (json.dumps(locations_json, indent=2) + "\n").encode("utf-8"),
        TRACKER / "scripts" / "autotracking" / "item_mapping.lua": item_lua.encode("utf-8"),
        TRACKER / "scripts" / "autotracking" / "location_mapping.lua": loc_lua.encode("utf-8"),
        TRACKER / "images" / "maps" / "underground.png": render_underground_map(),
    }
    for name, (label, accent, motif) in ICON_SPECS.items():
        files[TRACKER / "images" / "items" / f"{name}.png"] = render_icon(label, accent, motif)
    return files


def sync_tracker() -> None:
    expected = generate_expected_files()
    for path, content in expected.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
    print(f"Synced {len(expected)} PopTracker files in {TRACKER}")


def validate_tracker() -> list[str]:
    errors: list[str] = []
    expected = generate_expected_files()
    for path, content in expected.items():
        if not path.exists():
            errors.append(f"Missing generated file: {path.relative_to(ROOT)}")
        elif path.read_bytes() != content:
            errors.append(f"Out of sync: {path.relative_to(ROOT)} (run python tools/build_tracker.py --sync)")

    # Validate every JSON file in tracker/ and check image references
    for json_path in sorted(TRACKER.rglob("*.json")):
        try:
            data = json.loads(json_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"Invalid JSON in {json_path.relative_to(ROOT)}: {exc}")
            continue

        def _check_imgs(obj: Any) -> None:
            if isinstance(obj, dict):
                for k, v in obj.items():
                    if k in ("img", "chest_unopened_img", "chest_opened_img") and isinstance(v, str):
                        if not (TRACKER / v).is_file():
                            errors.append(f"Missing image {v} referenced in {json_path.relative_to(ROOT)}")
                    else:
                        _check_imgs(v)
            elif isinstance(obj, list):
                for item in obj:
                    _check_imgs(item)

        _check_imgs(data)

    # Verify every non-door location in Locations.py is mapped
    _, locations_mod, _ = load_world_tables()
    _, loc_mapping = build_locations_and_mapping(locations_mod)
    for name, data in locations_mod.advancement_table.items():
        if data.id is None or name.startswith("Approach Door "):
            continue
        if data.id not in loc_mapping:
            errors.append(f"Unmapped location in PopTracker: {name} (id={data.id})")

    return errors


def pack_zip(dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    files = sorted(p for p in TRACKER.rglob("*") if p.is_file())
    with zipfile.ZipFile(dest, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for path in files:
            rel = path.relative_to(TRACKER).as_posix()
            info = zipfile.ZipInfo(rel, date_time=ZIP_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            zf.writestr(info, path.read_bytes())
    print(f"Built {dest} ({dest.stat().st_size:,} bytes, {len(files)} files)")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sync", action="store_true", help="Regenerate synced PopTracker files and pixel assets")
    parser.add_argument("--check", action="store_true", help="Verify tracker/ is synced and valid")
    parser.add_argument("output", nargs="?", type=Path, default=DEFAULT_OUT, help="Output .zip path")
    args = parser.parse_args()

    if args.sync:
        sync_tracker()
        return 0

    errors = validate_tracker()
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    if args.check:
        print("PopTracker pack is valid and in sync.")
        return 0

    pack_zip(args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
