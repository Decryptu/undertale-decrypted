"""Export the world's per-area location catalog for the site (site/locations-data.json).

Usage:
    python tools/export_locations.py           # write site/locations-data.json
    python tools/export_locations.py --check   # fail if the file is out of date
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from build_tracker import classify_room_area, load_world_tables  # noqa: E402

DEFAULT_OUTPUT = ROOT / "site" / "locations-data.json"

AREA_META: list[dict[str, str]] = [
    {
        "id": "hub",
        "name": "Hub",
        "key": "None (starting hub)",
        "summary": "The flower room hub connects all five areas. Overflow items appear in the Hub Shop.",
    },
    {
        "id": "ruins",
        "name": "Ruins",
        "key": "Ruins Key",
        "summary": "From the Ruins entrance through Toriel's Home and the basement.",
    },
    {
        "id": "snowdin",
        "name": "Snowdin",
        "key": "Snowdin Key",
        "summary": "Snowdin Forest, Snowdin Town, Papyrus's fight and hangout.",
    },
    {
        "id": "waterfall",
        "name": "Waterfall",
        "key": "Waterfall Key",
        "summary": "Waterfall bridges, Piano Puzzle, Blook Acres, Gerson, Temmie Village, and Undyne.",
    },
    {
        "id": "hotland",
        "name": "Hotland",
        "key": "Hotland Key",
        "summary": "Alphys's Lab, True Lab, Hotland floors, MTT Resort, and shops.",
    },
    {
        "id": "core",
        "name": "CORE",
        "key": "Hotland Key",
        "summary": "CORE elevator rooms, trash can, and the Mettaton fight.",
    },
    {
        "id": "new_home",
        "name": "New Home",
        "key": "Open from Hub (Castle needs Home Keys or Key Pieces)",
        "summary": "New Home presents, keys, coffins, and the Throne Room goal.",
    },
    {
        "id": "global",
        "name": "Global (LOVE & Stats)",
        "key": "Genocide / All Routes",
        "summary": "Level-up milestones when Randomize LOVE or Randomize Stats is enabled.",
    },
]

BOSS_AND_DATE_LOCS = {
    "Toriel Fight",
    "Papyrus Fight",
    "Papyrus Hangout",
    "Undyne Fight",
    "Undyne Cook-off",
    "Undyne Letter",
    "Alphys Date",
    "Mettaton Fight",
    "Popato Chisps Machine",
}

LOCATION_NOTES: dict[str, str] = {
    "Deploy Dog at Artifact": "Locked to Dog Residue unless Randomize Dog Residue is enabled.",
    "Popato Chisps Machine": "True Lab; requires Complete Skeleton, Fish, Undyne Letter, and DT Extractor.",
    "Alphys Date": "Requires Complete Skeleton, Fish, and Undyne Letter.",
    "Undyne Cook-off": "Requires Complete Skeleton, Fish, and Papyrus/Undyne cleared.",
    "Undyne Letter": "Requires Papyrus Hangout and Undyne Cook-off.",
    "Papyrus Hangout": "Requires Complete Skeleton and Papyrus cleared.",
    "Papyrus Fight": "Requires Jump (Blue SOUL) if randomized.",
    "Undyne Fight": "Requires Spear Shield (Green SOUL) if randomized.",
    "Mettaton Fight": "Requires Yellow Bullets on Neutral/Pacifist if randomized.",
    "New Home Present 1": "Requires Home Keys or Key Pieces.",
    "New Home Present 2": "Requires Home Keys or Key Pieces.",
    "New Home Asgore's Room": "Requires Home Keys or Key Pieces.",
    "New Home At Coffins": "Requires Home Keys or Key Pieces.",
}


def extra_check(name: str, locations_mod: Any) -> tuple[str, str, str] | None:
    """Return (category, option, note) for the optional SAVE, mini-boss, monster and visit checks."""
    if name in locations_mod.SAVE_POINT_LOCATIONS:
        return "save", "save_point_checks", "Use the SAVE point (requires SAVE Point Checks enabled)."
    if name in locations_mod.MINI_BOSS_LOCATIONS:
        note = "Finish the encounter (requires Mini-boss Checks enabled)."
        if name == "Muffet Encounter":
            note += " Requires Loose Strings (Purple SOUL) on Neutral/Pacifist if randomized."
        return "miniboss", "mini_boss_checks", note
    if name in locations_mod.MONSTER_LOCATIONS:
        note = "Meet the monster in a random encounter (requires Monster Checks enabled)."
        if name == "Meet Gyftrot":
            note += " Only with Monster Randomization."
        return "monster", "monster_checks", note
    if name in locations_mod.VISIT_LOCATIONS:
        level = "Landmarks or All Rooms" if name in locations_mod.LANDMARK_LOCATIONS else "All Rooms"
        return "visit", "exploration_checks", f"Enter the room (requires Exploration Checks: {level})."
    return None


def location_note(name: str, is_bonus: bool) -> str:
    if name in LOCATION_NOTES:
        return LOCATION_NOTES[name]
    if name.startswith("Hapstablook Diary "):
        return "Requires Mystery Key."
    if is_bonus:
        return "Bonus chest (requires Bonus Locations enabled)."
    return ""


def location_category(name: str, is_bonus: bool) -> str:
    if is_bonus:
        return "bonus"
    if name == "Deploy Dog at Artifact":
        return "artifact"
    if name in BOSS_AND_DATE_LOCS:
        return "boss"
    if "Shop " in name or "Bake Sale" in name or "Hot Dog Sale" in name or "Hot Cat Sale" in name or "Nicecream" in name:
        return "shop"
    return "standard"


def routes_for(name: str, exclusion_table: dict[str, set[str]]) -> list[str]:
    return [r for r in ("neutral", "pacifist", "genocide", "all_routes") if name not in exclusion_table[r]]


def door_area(door_name: str) -> str:
    left = door_name.split(" <-> ")[0]
    area = classify_room_area(left)
    if area == "global":
        right = door_name.split(" <-> ")[-1]
        area = classify_room_area(right)
    return area if area != "global" else "ruins"


def build_payload() -> dict[str, Any]:
    _, locations_mod, er_data = load_world_tables()
    adv = locations_mod.advancement_table
    excl = locations_mod.exclusion_table
    chests = excl["ChestLocations"]

    static_locations: list[dict[str, Any]] = []
    doors_by_area: dict[str, list[dict[str, Any]]] = {a["id"]: [] for a in AREA_META}

    for name, data in adv.items():
        if data.id is None:
            continue
        if name.startswith("Hub Shop "):
            continue
        if name in excl["NoSpare"] or name in excl["NoKills"]:
            continue
        if name in excl["NoLove"] or name in excl["NoStats"]:
            continue
        if name.startswith("Approach Door "):
            door_label = name.removeprefix("Approach Door ")
            area_id = door_area(door_label)
            doors_by_area[area_id].append({"id": data.id, "name": name, "door": door_label})
            continue

        is_bonus = name in chests
        region = data.er_region
        scene = er_data.undertale_er_regions[region].game_scene if region in er_data.undertale_er_regions else region
        area_id = classify_room_area(scene, name)
        option = "bonus_locations" if is_bonus else ("rando_dog_residue" if name == "Deploy Dog at Artifact" else None)
        category, note = location_category(name, is_bonus), location_note(name, is_bonus)
        if extra := extra_check(name, locations_mod):
            category, option, note = extra
        static_locations.append(
            {
                "id": data.id,
                "name": name,
                "area": area_id,
                "room": region,
                "scene": scene,
                "category": category,
                "routes": routes_for(name, excl),
                "option": option,
                "note": note,
            }
        )

    area_order = {a["id"]: idx for idx, a in enumerate(AREA_META)}
    static_locations.sort(key=lambda item: (area_order[item["area"]], item["id"]))

    pools: list[dict[str, Any]] = [
        {
            "area": "hub",
            "name": "Hub Shop 1 – 500",
            "count": 500,
            "id_range": "1 – 500",
            "option": "Automatic overflow",
            "routes": ["neutral", "pacifist", "genocide", "all_routes"],
            "note": "Created automatically when item pool + Guaranteed Filler exceeds available locations.",
        },
        {
            "area": "ruins",
            "name": "Ruins Spare 1 – 100",
            "count": 100,
            "id_range": "78013 – 78112",
            "option": "spare_sanity",
            "routes": ["neutral", "pacifist", "all_routes"],
            "note": "Up to Spare Sanity Max checks for sparing random encounters in the Ruins.",
        },
        {
            "area": "ruins",
            "name": "Ruins Kill 1 – 100",
            "count": 100,
            "id_range": "6000 – 6099",
            "option": "kill_sanity",
            "routes": ["genocide", "all_routes"],
            "note": "Up to Ruins Kill Count (default 20) checks for defeating enemies in the Ruins.",
        },
        {
            "area": "snowdin",
            "name": "Snowdin Spare 1 – 100",
            "count": 100,
            "id_range": "78113 – 78212",
            "option": "spare_sanity",
            "routes": ["neutral", "pacifist", "all_routes"],
            "note": "Up to Spare Sanity Max checks for sparing random encounters in Snowdin.",
        },
        {
            "area": "snowdin",
            "name": "Snowdin Kill 1 – 100",
            "count": 100,
            "id_range": "7000 – 7099",
            "option": "kill_sanity",
            "routes": ["genocide", "all_routes"],
            "note": "Up to Snowdin Kill Count (default 16) checks for defeating enemies in Snowdin.",
        },
        {
            "area": "waterfall",
            "name": "Waterfall Spare 1 – 100",
            "count": 100,
            "id_range": "78213 – 78312",
            "option": "spare_sanity",
            "routes": ["neutral", "pacifist", "all_routes"],
            "note": "Up to Spare Sanity Max checks for sparing random encounters in Waterfall.",
        },
        {
            "area": "waterfall",
            "name": "Waterfall Kill 1 – 100",
            "count": 100,
            "id_range": "8000 – 8099",
            "option": "kill_sanity",
            "routes": ["genocide", "all_routes"],
            "note": "Up to Waterfall Kill Count (default 18) checks for defeating enemies in Waterfall.",
        },
        {
            "area": "hotland",
            "name": "Hotland Spare 1 – 100",
            "count": 100,
            "id_range": "78313 – 78412",
            "option": "spare_sanity",
            "routes": ["neutral", "pacifist", "all_routes"],
            "note": "Up to Spare Sanity Max checks for sparing random encounters in Hotland/CORE.",
        },
        {
            "area": "hotland",
            "name": "Hotland Kill 1 – 100",
            "count": 100,
            "id_range": "9000 – 9099",
            "option": "kill_sanity",
            "routes": ["genocide", "all_routes"],
            "note": "Up to Hotland Kill Count (default 40) checks for defeating enemies in Hotland/CORE.",
        },
        {
            "area": "global",
            "name": "LOVE 2 – 20",
            "count": 19,
            "id_range": "79902 – 79920",
            "option": "rando_love",
            "routes": ["genocide", "all_routes"],
            "note": "Level-up checks from LV 2 to LV 20.",
        },
        {
            "area": "global",
            "name": "ATK 2 – 20",
            "count": 19,
            "id_range": "79800 – 79818",
            "option": "rando_stats",
            "routes": ["genocide", "all_routes"],
            "note": "Attack stat milestone checks from LV 2 to LV 20.",
        },
        {
            "area": "global",
            "name": "DEF 5, 9, 13, 17, 20",
            "count": 5,
            "id_range": "79700 – 79704",
            "option": "rando_stats",
            "routes": ["genocide", "all_routes"],
            "note": "Defense stat milestone checks.",
        },
        {
            "area": "global",
            "name": "HP 2 – 20",
            "count": 19,
            "id_range": "79600 – 79618",
            "option": "rando_stats",
            "routes": ["genocide", "all_routes"],
            "note": "Max HP stat milestone checks from LV 2 to LV 20.",
        },
    ]

    return {
        "world": "Undertale Beta",
        "total_static_locations": len(static_locations),
        "total_door_locks": len(er_data.door_name_list),
        "areas": AREA_META,
        "locations": static_locations,
        "pools": pools,
        "doors_by_area": doors_by_area,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--check", action="store_true", help="Fail if output is missing or out of date")
    args = parser.parse_args()

    rendered = json.dumps(build_payload(), indent=2) + "\n"
    if args.check:
        if not args.output.is_file() or args.output.read_text(encoding="utf-8") != rendered:
            print(f"{args.output} is out of date; run python tools/export_locations.py", file=sys.stderr)
            return 1
        print(f"{args.output} is up to date.")
        return 0

    args.output.write_text(rendered, encoding="utf-8", newline="\n")
    print(f"Wrote {args.output} ({len(rendered):,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
