"""Export the world's option schema for the site's YAML generator (site/yaml-schema.json).

Run it with the Python of the Archipelago checkout made by tools/apworld-test.ps1, so the
common options (progression balancing, accessibility) come from Archipelago itself:

    $py = "$env:LOCALAPPDATA\\undertale-decrypted\\archipelago\\.venv\\Scripts\\python.exe"
    & $py tools/export_yaml_schema.py            # write site/yaml-schema.json
    & $py tools/export_yaml_schema.py --check    # fail if the file is out of date

Groups, route conditions and presets are presentation data kept in this file. Every option of
the world must belong to a group, so a new option fails the export until it is placed.
"""
from __future__ import annotations

import argparse
import importlib.util
import inspect
import json
import os
import sys
import types
from dataclasses import fields
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
WORLD = ROOT / "apworld" / "undertale_beta"
DEFAULT_OUTPUT = ROOT / "site" / "yaml-schema.json"
DEFAULT_AP = Path(os.environ.get("LOCALAPPDATA", "")) / "undertale-decrypted" / "archipelago"

# Options the generator leaves to Archipelago's own defaults (kept when a YAML is imported).
PASSTHROUGH = {
    "local_items", "non_local_items", "start_inventory", "start_inventory_from_pool",
    "start_hints", "start_location_hints", "exclude_locations", "priority_locations",
    "item_links", "plando_items",
}

GENOCIDE = ["genocide", "all_routes"]
SPARING = ["neutral", "pacifist", "all_routes"]
NEUTRAL = ["neutral", "all_routes"]

INTRODUCED_IN_030 = {
    "balance_procedural_spells", "monster_randomization", "faster_story",
    "starting_gold", "starting_fun", "trap_link", "hub_shop_minimum", "rando_fight_button",
}

INTRODUCED_IN_040 = {
    "save_point_checks", "mini_boss_checks", "exploration_checks", "music_shuffle", "encounter_rate",
    "gold_rate", "enemy_damage", "chaos_traps", "chaos_trap_types", "monster_checks", "enemy_health",
    "walk_speed", "boon_percentage", "boon_types", "death_link_amnesty",
}

# The groups come from the world's option_groups.py. These are the ids the site uses for them.
GROUP_IDS = {
    "Goal": "goal",
    "Locations and doors": "world",
    "SOUL abilities": "soul",
    "Spells": "spells",
    "Gameplay": "gameplay",
    "Spare Sanity": "spare",
    "Genocide: kills and stats": "genocide",
    "Neutral: Asgore": "neutral",
    "Item pool": "items",
    "Traps": "traps",
    "Archipelago": "archipelago",
}
# Archipelago keeps these two in its own Game Options group.
COMMON_OPTIONS = ["progression_balancing", "accessibility"]

# When an option has an effect, from its own description. Each entry is a list of
# (option, accepted values) pairs that must all hold.
CONDITIONS: dict[str, list[tuple[str, list[Any]]]] = {
    "key_pieces": [("key_hunt", [True])],
    "extra_key_pieces": [("key_hunt", [True])],
    "door_locks": [("entrance_rando", [False])],
    "mandatory_door_locks": [("entrance_rando", [False])],
    "excluded_door_locks": [("entrance_rando", [False])],
    "rando_shoot": [("route_required", ["neutral", "pacifist", "all_routes"])],
    "rando_fight_button": [("route_required", ["neutral", "pacifist"])],
    "spare_sanity": [("route_required", SPARING)],
    "spare_sanity_max": [("route_required", SPARING), ("spare_sanity", ["unlocked", "locked"])],
    "spare_sanity_pack_size": [("route_required", SPARING), ("spare_sanity", ["locked"])],
    "kill_sanity": [("route_required", GENOCIDE)],
    "kill_sanity_pack_size": [("route_required", GENOCIDE), ("kill_sanity", ["locked"])],
    "ruins_kill_count": [("route_required", GENOCIDE)],
    "snowdin_kill_count": [("route_required", GENOCIDE)],
    "waterfall_kill_count": [("route_required", GENOCIDE)],
    "hotland_kill_count": [("route_required", GENOCIDE)],
    "rando_love": [("route_required", GENOCIDE)],
    "rando_stats": [("route_required", GENOCIDE)],
    "sans_req_hp": [("route_required", GENOCIDE)],
    "sans_req_inv_tier": [("route_required", GENOCIDE)],
    "undying_req_hp": [("route_required", GENOCIDE)],
    "undying_req_atk": [("route_required", GENOCIDE)],
    "undying_req_def": [("route_required", GENOCIDE)],
    "asgore_req_atk": [("route_required", NEUTRAL)],
    "asgore_req_def": [("route_required", NEUTRAL)],
    "monster_checks": [("route_required", SPARING)],
    "boon_percentage": [("only_flakes", [False])],
    "boon_types": [("only_flakes", [False]), ("boon_percentage", list(range(1, 101)))],
    "death_link_amnesty": [("death_link", [True])],
    "chaos_trap_types": [("chaos_traps", list(range(1, 31)))],
    "love_reduction_traps": [("route_required", GENOCIDE), ("rando_love", [True])],
    "max_hp_reduction_traps": [("route_required", GENOCIDE), ("rando_stats", [True])],
    "atk_reduction_traps": [("route_required", GENOCIDE), ("rando_stats", [True])],
    "def_reduction_traps": [("route_required", GENOCIDE), ("rando_stats", [True])],
}

# The values come from the world's options_presets, by name.
PRESETS: list[dict[str, str]] = [
    {"id": "default", "name": "First run",
     "description": "Neutral route with the world's defaults. The best place to start."},
    {"id": "pacifist", "name": "True Pacifist",
     "description": "Spare everyone. Dates, the True Lab and the SOUL abilities are in the pool."},
    {"id": "genocide", "name": "Genocide",
     "description": "Kills, LOVE and stats are checks. Population Packs unlock each area's encounters."},
    {"id": "sparesanity", "name": "Spare Sanity",
     "description": "Neutral with every random-encounter spare as a check, unlocked in packs."},
    {"id": "doors", "name": "Locked doors",
     "description": "Start with no area key, hunt Key Pieces and open 30 locked transitions."},
    {"id": "explorer", "name": "Explorer",
     "description": "SAVE points, mini-bosses, monsters and landmarks are checks, with shuffled music and a few surprises."},
    {"id": "all", "name": "All routes",
     "description": "Finish Neutral, Pacifist and Genocide in one slot. Long."},
]


def load_options(ap: Path):
    sys.path.insert(0, str(ap))
    import Options as options_lib  # type: ignore  # noqa: E402

    pkg = types.ModuleType("undertale_beta")
    pkg.__path__ = [str(WORLD)]
    sys.modules["undertale_beta"] = pkg
    modules = {}
    for name in ("er_data", "Options", "option_groups"):
        spec = importlib.util.spec_from_file_location(f"undertale_beta.{name}", WORLD / f"{name}.py")
        module = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = module
        spec.loader.exec_module(module)
        modules[name] = module
    world_version = json.loads((WORLD / "archipelago.json").read_text(encoding="utf-8"))["world_version"]
    return options_lib, modules["Options"], modules["option_groups"], world_version


def clean_doc(cls: type) -> str:
    doc = inspect.getdoc(cls) or ""
    paragraphs, current = [], []
    for line in (raw.strip() for raw in doc.splitlines()):
        if line:
            current.append(line)
        elif current:
            paragraphs.append(" ".join(current))
            current = []
    if current:
        paragraphs.append(" ".join(current))
    return "\n\n".join(paragraphs)


def humanize(key: str) -> str:
    return " ".join(part.capitalize() for part in key.split("_"))


def serialize(key: str, cls: type, lib) -> dict[str, Any]:
    entry: dict[str, Any] = {
        "key": key,
        "displayName": getattr(cls, "display_name", "") or humanize(key),
        "description": clean_doc(cls),
    }
    if issubclass(cls, lib.Toggle):
        entry.update(kind="toggle", default=bool(cls.default))
    elif issubclass(cls, lib.Choice):
        names = {}
        for value, name in sorted(cls.name_lookup.items()):
            names[name] = value
        entry.update(kind="choice", default=cls.name_lookup[cls.default],
                     choices=[{"value": n, "label": humanize(n)} for n in names])
        aliases = {a: cls.name_lookup[v] for a, v in cls.options.items() if a not in names}
        if aliases:
            entry["aliases"] = aliases
    elif issubclass(cls, lib.Range):
        special = getattr(cls, "special_range_names", None)
        default_val = special[cls.default] if (special and cls.default in special) else cls.default
        entry.update(kind="range", default=int(default_val), min=int(cls.range_start), max=int(cls.range_end))
        if special:
            entry["specialValues"] = {k: int(v) for k, v in special.items()}
    elif issubclass(cls, lib.OptionSet):
        entry.update(kind="set", default=sorted(cls.default), validKeys=sorted(cls.valid_keys))
    else:
        raise ValueError(f"Unsupported option type for {key}: {cls!r}")
    if key in CONDITIONS:
        entry["when"] = [{"option": o, "values": v} for o, v in CONDITIONS[key]]
    if key in INTRODUCED_IN_030:
        entry["sinceRelease"] = "0.3.0"
    if key in INTRODUCED_IN_040:
        entry["sinceRelease"] = "0.4.0"
    return entry


def build_schema(ap: Path) -> dict[str, Any]:
    lib, options_mod, groups_mod, world_version = load_options(ap)
    def resolve(annotation):
        # Archipelago's own dataclass fields are string annotations (postponed evaluation).
        if isinstance(annotation, str):
            return getattr(options_mod, annotation, None) or getattr(lib, annotation)
        return annotation

    declared = {f.name: resolve(f.type) for f in fields(options_mod.UndertaleOptions) if f.name not in PASSTHROUGH}
    key_of = {cls: key for key, cls in declared.items()}
    groups = [{"id": GROUP_IDS[group.name], "name": group.name, "startCollapsed": group.start_collapsed,
               "options": [key_of[cls] for cls in group.options]} for group in groups_mod.option_groups]
    groups[-1]["options"] += COMMON_OPTIONS
    grouped = [key for group in groups for key in group["options"]]
    missing = sorted(set(declared) - set(grouped))
    unknown = sorted(set(grouped) - set(declared))
    if missing or unknown:
        raise SystemExit(f"Group table out of date. Unplaced: {missing}. Not in the world: {unknown}.")
    options = {key: serialize(key, declared[key], lib) for key in grouped}
    unlisted = set(groups_mod.options_presets) - {preset["name"] for preset in PRESETS}
    if unlisted:
        raise SystemExit(f"Presets without a description for the site: {sorted(unlisted)}")
    presets = [{**preset, "values": groups_mod.options_presets.get(preset["name"], {})} for preset in PRESETS]
    for preset in presets:
        for key in preset["values"]:
            if key not in options:
                raise SystemExit(f"Preset {preset['id']} sets unknown option {key}")
    game = json.loads((WORLD / "archipelago.json").read_text(encoding="utf-8"))["game"]
    return {
        "game": game,
        "worldVersion": world_version,
        "groups": groups,
        "options": options,
        "presets": presets,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--archipelago", type=Path, default=DEFAULT_AP, help="Archipelago source checkout")
    parser.add_argument("--check", action="store_true", help="fail if the output file is out of date")
    args = parser.parse_args()
    rendered = json.dumps(build_schema(args.archipelago), indent=2, ensure_ascii=False) + "\n"
    if args.check:
        if not args.output.exists() or args.output.read_text(encoding="utf-8") != rendered:
            print(f"{args.output} is out of date: run tools/export_yaml_schema.py", file=sys.stderr)
            return 1
        print(f"{args.output} is up to date")
        return 0
    args.output.write_text(rendered, encoding="utf-8", newline="\n")
    print(f"Wrote {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
