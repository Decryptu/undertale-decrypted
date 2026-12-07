import json
import unittest
from argparse import Namespace

from BaseClasses import CollectionState, MultiWorld
from worlds.AutoWorld import call_all

from . import UndertaleTestBase
from .. import UndertaleWorld


def _regenerate_for_ut(slot_data: dict) -> tuple[MultiWorld, UndertaleWorld]:
    """Simulate Universal Tracker yaml-less regeneration from network slot_data."""
    # Round-trip through JSON to match what UT receives from the Archipelago server.
    wire_slot_data = json.loads(json.dumps(slot_data, default=list))

    multiworld = MultiWorld(1)
    multiworld.game = {1: UndertaleWorld.game}
    multiworld.player_name = {1: "Player1"}
    multiworld.set_seed(99999)

    args = Namespace()
    for name, option in UndertaleWorld.options_dataclass.type_hints.items():
        setattr(args, name, {1: option.from_any(option.default)})
    multiworld.set_options(args)
    multiworld.state = CollectionState(multiworld)

    world: UndertaleWorld = multiworld.worlds[1]
    passthrough = world.interpret_slot_data(wire_slot_data)
    multiworld.re_gen_passthrough = {UndertaleWorld.game: passthrough}

    for step in ("generate_early", "create_regions", "create_items", "set_rules", "connect_entrances"):
        call_all(multiworld, step)

    return multiworld, world


class TestUniversalTrackerContract(unittest.TestCase):
    def test_ut_can_gen_without_yaml_flag(self) -> None:
        self.assertTrue(UndertaleWorld.ut_can_gen_without_yaml)


class TestUTPacifistPassthrough(UndertaleTestBase):
    options = {
        "route_required": "pacifist",
        "starting_area": "waterfall",
        "rando_jump": True,
        "rando_shoot": True,
        "rando_strings": True,
        "rando_shield": True,
        "rando_dog_residue": True,
        "bonus_locations": False,
        "spare_sanity": "locked",
        "spare_sanity_max": 8,
        "spare_sanity_pack_size": 3,
    }

    def test_ut_matches_seed_without_yaml(self) -> None:
        slot_data = self.world.fill_slot_data()
        ut_mw, ut_world = _regenerate_for_ut(slot_data)

        self.assertEqual(ut_world.options.route_required.current_key, "pacifist")
        self.assertEqual(ut_world.options.starting_area.current_key, "waterfall")
        self.assertTrue(ut_world.options.rando_dog_residue.value)
        self.assertFalse(ut_world.options.bonus_locations.value)
        self.assertEqual(ut_world.options.spare_sanity.current_key, "locked")
        self.assertEqual(ut_world.options.spare_sanity_max.value, 8)
        self.assertEqual(ut_world.options.spare_sanity_pack_size.value, 3)

        orig_locs = {loc.name: loc.address for loc in self.multiworld.get_locations(self.player)}
        ut_locs = {loc.name: loc.address for loc in ut_mw.get_locations(1)}
        self.assertEqual(ut_locs, orig_locs)

        # Completion rule should require the full Pacifist chain, not just Home keys.
        state = CollectionState(ut_mw)
        for name in ("Left Home Key", "Right Home Key"):
            state.collect(ut_world.create_item(name))
        self.assertFalse(ut_mw.completion_condition[1](state))
        for name in (
            "Snowdin Key",
            "Waterfall Key",
            "Hotland Key",
            "Complete Skeleton",
            "Fish",
            "Undyne Letter",
            "DT Extractor",
            "Jump",
            "Yellow Bullets",
            "Loose Strings",
            "Spear Shield",
        ):
            state.collect(ut_world.create_item(name))
        self.assertTrue(ut_mw.completion_condition[1](state))


class TestUTGenocideCustomKillsAndHubShop(UndertaleTestBase):
    options = {
        "route_required": "genocide",
        "starting_area": "snowdin",
        "kill_sanity": "locked",
        "kill_sanity_pack_size": 4,
        "ruins_kill_count": 10,
        "snowdin_kill_count": 8,
        "waterfall_kill_count": 12,
        "hotland_kill_count": 20,
        "rando_love": True,
        "rando_stats": True,
        "bonus_locations": False,
        "love_reduction_traps": 56,
        "max_hp_reduction_traps": 24,
        "atk_reduction_traps": 24,
        "def_reduction_traps": 15,
    }

    def test_ut_matches_custom_kills_and_hub_shop_count(self) -> None:
        slot_data = self.world.fill_slot_data()
        self.assertGreater(slot_data["hub_shop_count"], 0)
        ut_mw, ut_world = _regenerate_for_ut(slot_data)

        self.assertEqual(ut_world.options.route_required.current_key, "genocide")
        self.assertEqual(ut_world.options.kill_sanity.current_key, "locked")
        self.assertEqual(ut_world.options.ruins_kill_count.value, 10)
        self.assertEqual(ut_world.options.snowdin_kill_count.value, 8)
        self.assertEqual(ut_world.options.waterfall_kill_count.value, 12)
        self.assertEqual(ut_world.options.hotland_kill_count.value, 20)
        self.assertEqual(ut_world.hub_shop_count, self.world.hub_shop_count)

        orig_locs = {loc.name: loc.address for loc in self.multiworld.get_locations(self.player)}
        ut_locs = {loc.name: loc.address for loc in ut_mw.get_locations(1)}
        self.assertEqual(ut_locs, orig_locs)


class TestUTAllRoutesKeyHuntAndDoors(UndertaleTestBase):
    options = {
        "route_required": "all_routes",
        "starting_area": "none",
        "key_hunt": True,
        "key_pieces": 5,
        "extra_key_pieces": 2,
        "door_locks": 15,
        "mandatory_door_locks": {"room_ruins1 <-> room_ruins2"},
        "excluded_door_locks": {"room_ruins2 <-> room_ruins3"},
        "procedural_spell_amount": 3,
    }

    def test_ut_matches_locked_doors_and_key_hunt(self) -> None:
        slot_data = self.world.fill_slot_data()
        ut_mw, ut_world = _regenerate_for_ut(slot_data)

        self.assertEqual(ut_world.all_door_locks, self.world.all_door_locks)
        self.assertIn("room_ruins1 <-> room_ruins2", ut_world.all_door_locks)
        self.assertNotIn("room_ruins2 <-> room_ruins3", ut_world.all_door_locks)
        self.assertTrue(ut_world.options.key_hunt.value)
        self.assertEqual(ut_world.options.key_pieces.value, 5)

        orig_locs = {loc.name: loc.address for loc in self.multiworld.get_locations(self.player)}
        ut_locs = {loc.name: loc.address for loc in ut_mw.get_locations(1)}
        self.assertEqual(ut_locs, orig_locs)


class TestUTEntranceRandoAndGiftingPassthrough(UndertaleTestBase):
    options = {
        "route_required": "neutral",
        "entrance_rando": True,
        "gifting": True,
    }

    def test_ut_restores_entrance_pairings_and_gifting(self) -> None:
        slot_data = self.world.fill_slot_data()
        ut_mw, ut_world = _regenerate_for_ut(slot_data)

        self.assertTrue(ut_world.options.entrance_rando.value)
        self.assertTrue(ut_world.options.gifting.value)
        self.assertEqual(ut_world.entrance_pairings, self.world.entrance_pairings)

        for src, _dst in self.world.entrance_pairings[:25]:
            orig_target = self.multiworld.get_entrance(src, self.player).connected_region.name
            ut_target = ut_mw.get_entrance(src, 1).connected_region.name
            self.assertEqual(ut_target, orig_target)
