import unittest

from BaseClasses import CollectionState, MultiWorld

from . import UndertaleTestBase
from .. import UndertaleWorld
from ..tracker_logic import locations_in_logic, rebuild_multiworld


def _regenerate_for_ut(slot_data: dict) -> tuple[MultiWorld, UndertaleWorld]:
    """Simulate Universal Tracker yaml-less regeneration from network slot_data."""
    multiworld = rebuild_multiworld(slot_data)
    return multiworld, multiworld.worlds[1]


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


class TrackerLogicMixin:
    """The client's in-logic checks must match what generation considers reachable."""

    def test_in_logic_matches_generation(self) -> None:
        tracked = rebuild_multiworld(self.world.fill_slot_data())
        items = list(self.multiworld.precollected_items[self.player])
        pool = [item for item in self.multiworld.itempool if item.player == self.player and item.code]
        self.multiworld.random.shuffle(pool)
        state = CollectionState(self.multiworld)
        previous = set()
        for start in range(0, len(pool) + 1, max(1, len(pool) // 6)):
            expected = {
                location.address for location in self.multiworld.get_locations(self.player)
                if location.address is not None and location.can_reach(state)
            }
            found = locations_in_logic(tracked, [item.code for item in items])
            self.assertEqual(found, expected)
            self.assertGreaterEqual(found, previous)
            previous = found
            for item in pool[start:start + max(1, len(pool) // 6)]:
                items.append(item)
                state.collect(item, prevent_sweep=True)
        self.assertTrue(previous)


class TestTrackerLogicDefault(TrackerLogicMixin, UndertaleTestBase):
    options = {}


class TestTrackerLogicEntranceRando(TrackerLogicMixin, UndertaleTestBase):
    options = {"entrance_rando": True, "advanced_logic": True, "exploration_checks": "all_rooms"}

    def test_hints_name_a_shuffled_door(self) -> None:
        hint_data: dict = {}
        self.world.extend_hint_information(hint_data)
        hints = hint_data[self.player]
        doors = {
            ", door to ".join(room.removeprefix("room_") for room in source.split(" -> "))
            for source, _ in self.world.entrance_pairings
        }
        self.assertTrue(hints)
        self.assertLessEqual(set(hints.values()), doors)
        for location in self.multiworld.get_locations(self.player):
            if location.address not in hints:
                continue
            source, destination = hints[location.address].split(", door to ")
            entrance = self.multiworld.get_entrance(f"room_{source} -> room_{destination}", self.player)
            if location.parent_region.entrances == [entrance]:
                self.assertEqual(entrance.connected_region, location.parent_region)


class TestTrackerLogicPacifist(TrackerLogicMixin, UndertaleTestBase):
    options = {"route_required": "pacifist", "rando_jump": True, "rando_shoot": True, "rando_strings": True,
               "rando_shield": True, "rando_item_button": True, "rando_dog_residue": True, "prog_armor": True,
               "spare_sanity": "locked", "door_locks": 40}


class TestTrackerLogicGenocide(TrackerLogicMixin, UndertaleTestBase):
    options = {"route_required": "genocide", "kill_sanity": "locked", "rando_love": True, "rando_stats": True,
               "prog_weapons": True, "prog_armor": True, "monster_randomization": True}


class TestHintsWithoutEntranceRando(UndertaleTestBase):
    def test_no_entrance_text(self) -> None:
        hint_data: dict = {}
        self.world.extend_hint_information(hint_data)
        self.assertEqual(hint_data, {})
