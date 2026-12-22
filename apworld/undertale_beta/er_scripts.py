# Ported from jonloveslegos/Archipelago, worlds/undertale_beta/er_scripts.py
# at d761399d82480452e3c1c5a420079eef1e18d065 (release undertale-beta-2.0.0-3.2-fix), MIT License.
from collections import deque
from typing import TYPE_CHECKING, Dict, List, Sequence, Tuple
from BaseClasses import CollectionState, EntranceType, Item, Location, Region
from entrance_rando import disconnect_entrance_for_randomization, randomize_entrances
from .Locations import exclusion_table, optional_check_enabled, monster_rooms, MONSTER_LOCATIONS, GENOCIDE_ROYAL_GUARDS_ROOM
from .Locations import advancement_table as location_table
from .er_data import (
    undertale_er_regions,
    portal_mapping,
    Portal,
    excluded_rooms,
    genocide_missing_rooms,
    neutral_missing_rooms,
)
from .er_rules import set_er_region_rules
from rule_builder.rules import CanReachLocation, CanReachRegion

if TYPE_CHECKING:
    from . import UndertaleWorld


class UndertaleERItem(Item):
    game: str = "Undertale Beta"


class UndertaleERLocation(Location):
    game: str = "Undertale Beta"


def create_er_regions_vanilla(world: "UndertaleWorld"):
    regions: Dict[str, Region] = {}

    for region_name, region_data in undertale_er_regions.items():
            regions[region_name] = Region(region_name, world.player, world.multiworld)

    # Which monsters keep showing up depends on the shuffled encounters.
    missing_monsters = MONSTER_LOCATIONS - {f"Meet {monster}" for monster in monster_rooms(world.encounters)}
    for location_name, location_id in location_table.items():
        if regions.__contains__(location_table[location_name].er_region) and (
                location_name not in exclusion_table["NoKills"]) and (
                location_name not in exclusion_table["NoStats"] or (world.options.rando_stats and (
                world.options.route_required == "genocide" or world.options.route_required == "all_routes"))) and (
                location_name not in exclusion_table["ChestLocations"] or
                world.options.bonus_locations) and (
                "Hub Shop " not in location_name) and (
                location_name not in exclusion_table["NoLove"] or (world.options.rando_love and (
                world.options.route_required == "genocide" or world.options.route_required == "all_routes"))) and (
                location_name not in exclusion_table["NoSpare"]) and \
                optional_check_enabled(location_name, world.options) and \
                location_name not in missing_monsters and \
                location_name not in exclusion_table[world.options.route_required.current_key]:
            if "Approach Door " not in location_name or (location_name.removeprefix("Approach Door ") in world.all_door_locks):
                region_name = location_table[location_name].er_region
                if location_name == "Royal Guards Encounter" and world.options.route_required == "genocide":
                    region_name = GENOCIDE_ROYAL_GUARDS_ROOM
                region = regions[region_name]
                location = UndertaleERLocation(world.player, location_name, location_id.id, region)
                region.locations.append(location)

    for region_name, region_data in undertale_er_regions.items():
        if world.options.spare_sanity != 0 and world.options.route_required != "genocide":
            if region_name == "Ruins Grind Rooms":
                regions[region_name].locations += [
                    UndertaleERLocation(world.player, "Ruins Spare " + str(i + 1), 78013 + i, regions[region_name])
                    for i in range(world.options.spare_sanity_max.value)]
            elif region_name == "Snowdin Grind Rooms":
                regions[region_name].locations += [
                    UndertaleERLocation(world.player, "Snowdin Spare " + str(i + 1), 78113 + i,
                                        regions[region_name]) for i in
                    range(world.options.spare_sanity_max.value)]
            elif region_name == "Waterfall Grind Rooms":
                regions[region_name].locations += [
                    UndertaleERLocation(world.player, "Waterfall Spare " + str(i + 1), 78213 + i,
                                        regions[region_name]) for i in
                    range(world.options.spare_sanity_max.value)]
            elif region_name == "Hotland Grind Rooms":
                regions[region_name].locations += [
                    UndertaleERLocation(world.player, "Hotland Spare " + str(i + 1), 78313 + i,
                                        regions[region_name]) for i in
                    range(world.options.spare_sanity_max.value)]
        if world.options.kill_sanity != 0 and (
                world.options.route_required == "genocide" or world.options.route_required == "all_routes"):
            if region_name == "Ruins Grind Rooms":
                regions[region_name].locations += [
                    UndertaleERLocation(world.player, "Ruins Kill " + str(i + 1), 6000 + i, regions[region_name])
                    for i in range(world.options.ruins_kill_count.value)]
            elif region_name == "Snowdin Grind Rooms":
                regions[region_name].locations += [
                    UndertaleERLocation(world.player, "Snowdin Kill " + str(i + 1), 7000 + i,
                                        regions[region_name]) for i in
                    range(world.options.snowdin_kill_count.value)]
            elif region_name == "Waterfall Grind Rooms":
                regions[region_name].locations += [
                    UndertaleERLocation(world.player, "Waterfall Kill " + str(i + 1), 8000 + i,
                                        regions[region_name]) for i in
                    range(world.options.waterfall_kill_count.value)]
            elif region_name == "Hotland Grind Rooms":
                regions[region_name].locations += [
                    UndertaleERLocation(world.player, "Hotland Kill " + str(i + 1), 9000 + i,
                                        regions[region_name]) for i in
                    range(world.options.hotland_kill_count.value)]

    for region in regions.values():
        world.multiworld.regions.append(region)

    set_er_region_rules(world)
    for portal in portal_mapping:
        world.get_region(portal.region).add_exits({portal.destination: portal.destination_string()})

    undertale_er_add_extra_region_info(world, regions)


def _excluded_er_rooms(world: "UndertaleWorld") -> set[str]:
    excluded = set(excluded_rooms)
    excluded.add("room_castle_throneroom")
    route = world.options.route_required.current_key
    if route == "neutral":
        excluded.update(neutral_missing_rooms)
    elif route == "genocide":
        excluded.update(genocide_missing_rooms)
    return excluded


MAX_ER_ATTEMPTS = 20
MIN_STARTING_CHECKS = 3


def assemble_er(world: "UndertaleWorld") -> List[Tuple[str, str]]:
    excluded = _excluded_er_rooms(world)
    randomizable_names = {
        portal.destination_string()
        for portal in portal_mapping
        if portal.scene() not in excluded and portal.destination_scene() not in excluded
    }
    randomized_exits = [
        ex
        for region in world.multiworld.get_regions(world.player)
        for ex in region.exits
        if ex.name in randomizable_names and ex.connected_region is not None
    ]
    for _attempt in range(MAX_ER_ATTEMPTS):
        # Also undoes the previous attempt.
        for ex in randomized_exits:
            ex.randomization_type = EntranceType.TWO_WAY
            ex.randomization_group = 0
            disconnect_entrance_for_randomization(ex)
        er_state = randomize_entrances(
            world,
            coupled=True,
            target_group_lookup={0: [0]},
        )
        if _starting_check_count(world) >= MIN_STARTING_CHECKS:
            break
    return list(er_state.pairings)


def _starting_check_count(world: "UndertaleWorld") -> int:
    """Count the checks open from the start. Without any, a solo seed cannot be filled."""
    state = CollectionState(world.multiworld)
    return sum(
        location.address is not None and location.item is None and location.can_reach(state)
        for location in world.multiworld.get_locations(world.player)
    )


def apply_er_pairings(
    world: "UndertaleWorld",
    pairings: Sequence[Sequence[str]],
) -> List[Tuple[str, str]]:
    exit_by_name = {
        ex.name: ex
        for region in world.multiworld.get_regions(world.player)
        for ex in region.exits
    }
    normalized: List[Tuple[str, str]] = [(str(src), str(dst)) for src, dst in pairings]
    targets: Dict[str, Region] = {}
    for src_name, dst_name in normalized:
        if src_name in exit_by_name and dst_name in exit_by_name:
            targets[src_name] = exit_by_name[dst_name].parent_region
    for src_name in targets:
        ex = exit_by_name[src_name]
        if ex.connected_region is not None:
            ex.connected_region.entrances.remove(ex)
            ex.connected_region = None
    for src_name, target_region in targets.items():
        exit_by_name[src_name].connect(target_region)
    return normalized


def er_hint_text(world: "UndertaleWorld") -> Dict[int, str]:
    """For each location behind shuffled doors, the last one to take on the shortest way from the Hub."""
    shuffled = {source for source, _ in world.entrance_pairings}
    last_door: Dict[Region, str] = {world.get_region("Menu"): ""}
    queue = deque(last_door)
    while queue:
        region = queue.popleft()
        for ex in region.exits:
            if ex.connected_region is not None and ex.connected_region not in last_door:
                last_door[ex.connected_region] = ex.name if ex.name in shuffled else last_door[region]
                queue.append(ex.connected_region)
    hints: Dict[int, str] = {}
    for region, door in last_door.items():
        # Random encounters happen in many rooms, so no single door leads to them.
        if not door or region.name.endswith(" Grind Rooms"):
            continue
        source, vanilla_destination = (room.removeprefix("room_") for room in door.split(" -> "))
        for location in region.locations:
            if location.address is not None:
                hints[location.address] = f"{source}, door to {vanilla_destination}"
    return hints


def undertale_er_add_extra_region_info(world: "UndertaleWorld", regions: Dict[str, Region]):

    world.multiworld.register_indirect_condition(regions["room_fire_shootguy_2"],
                                                 world.multiworld.get_entrance("Fire Door 1 Block", world.player))
    world.multiworld.register_indirect_condition(regions["room_fire_shootguy_1"],
                                                 world.multiworld.get_entrance("Fire Door 1 Block", world.player))

    world.multiworld.register_indirect_condition(regions["room_fire_shootguy_3"],
                                                 world.multiworld.get_entrance("Fire Door 2 Block", world.player))
    world.multiworld.register_indirect_condition(regions["room_fire_shootguy_4"],
                                                 world.multiworld.get_entrance("Fire Door 2 Block", world.player))

    world.multiworld.register_indirect_condition(regions["room_water_undynefinal"],
                                                 world.multiworld.get_entrance("room_water20 -> room_water21", world.player))
    world.multiworld.register_indirect_condition(regions["room_fire_newsreport"],
                                                 world.multiworld.get_entrance("room_fire_elevator -> room_fire_elevator_l2", world.player))
    world.multiworld.register_indirect_condition(regions["room_fire_newsreport"],
                                                 world.multiworld.get_entrance("room_fire_elevator -> room_fire_elevator_l3", world.player))
    world.multiworld.register_indirect_condition(regions["room_fire_multitile"],
                                                 world.multiworld.get_entrance("room_fire_elevator -> room_fire_elevator_r3", world.player))
    world.multiworld.register_indirect_condition(regions["room_fire_spider"],
                                                 world.multiworld.get_entrance("room_fire_elevator -> room_fire_elevator_r3", world.player))

    if world.options.route_required.current_key == "neutral":
        world.set_completion_rule(CanReachRegion("room_castle_throneroom"))
    elif world.options.route_required.current_key == "pacifist" or \
            world.options.route_required.current_key == "all_routes":
        world.set_completion_rule(CanReachRegion("room_castle_throneroom") & CanReachLocation("Popato Chisps Machine"))
    elif world.options.route_required.current_key == "genocide":
        world.set_completion_rule(CanReachRegion("room_castle_throneroom"))
