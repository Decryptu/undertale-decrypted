"""Which checks are in logic, for the in-game tracker.

The client rebuilds the slot's world from its slot data, the way Universal Tracker does without a YAML.
"""
import json
from argparse import Namespace
from typing import Any, Iterable, Mapping, Set

from BaseClasses import CollectionState, MultiWorld
from worlds.AutoWorld import call_all

from . import UndertaleWorld

PLAYER = 1
STEPS = ("generate_early", "create_regions", "create_items", "set_rules", "connect_entrances")


def rebuild_multiworld(slot_data: Mapping[str, Any]) -> MultiWorld:
    multiworld = MultiWorld(1)
    multiworld.game = {PLAYER: UndertaleWorld.game}
    multiworld.player_name = {PLAYER: "Player1"}
    multiworld.set_seed(0)
    args = Namespace()
    for name, option in UndertaleWorld.options_dataclass.type_hints.items():
        setattr(args, name, {PLAYER: option.from_any(option.default)})
    multiworld.set_options(args)
    multiworld.state = CollectionState(multiworld)
    world = multiworld.worlds[PLAYER]
    # Generation edits some of the options it is given.
    passthrough = world.interpret_slot_data(json.loads(json.dumps(slot_data, default=list)))
    multiworld.re_gen_passthrough = {UndertaleWorld.game: passthrough}
    for step in STEPS:
        call_all(multiworld, step)
    # The server sends the starting items along with the others.
    multiworld.precollected_items[PLAYER].clear()
    return multiworld


def locations_in_logic(multiworld: MultiWorld, item_ids: Iterable[int]) -> Set[int]:
    """IDs of every location the received items open, checked or not."""
    world = multiworld.worlds[PLAYER]
    state = CollectionState(multiworld)
    for item_id in item_ids:
        name = world.item_id_to_name.get(item_id)
        if name is not None:
            state.collect(world.create_item(name), prevent_sweep=True)
    return {
        location.address for location in multiworld.get_locations(PLAYER)
        if location.address is not None and location.can_reach(state)
    }
