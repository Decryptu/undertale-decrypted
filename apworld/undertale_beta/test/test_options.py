from ..er_data import genocide_missing_rooms, neutral_missing_rooms
from . import UndertaleTestBase


class TestGenocideOptionConflicts(UndertaleTestBase):
    options = {
        "route_required": "genocide",
        "rando_shoot": True,
        "rando_fight_button": True,
        "spare_sanity": "locked",
        "spare_sanity_max": 10,
        "accessibility": "full",
    }

    def test_yellow_shot_forced_off(self) -> None:
        self.assertEqual(self.world.options.rando_shoot.value, 0)
        pool_names = [item.name for item in self.multiworld.itempool]
        precollected_names = [item.name for item in self.multiworld.precollected_items[self.player]]
        self.assertNotIn("Yellow Bullets", pool_names)
        self.assertIn("Yellow Bullets", precollected_names)

    def test_fight_available_for_genocide(self) -> None:
        self.assertFalse(self.world.options.rando_fight_button)
        self.assertNotIn("FIGHT", [item.name for item in self.multiworld.itempool])

    def test_spare_sanity_forced_off(self) -> None:
        self.assertEqual(self.world.options.spare_sanity.value, 0)
        location_names = {loc.name for loc in self.multiworld.get_locations(self.player)}
        self.assertFalse(any(" Spare " in name for name in location_names))
        pool_names = [item.name for item in self.multiworld.itempool]
        for area_spare in ("Ruins Spare", "Snowdin Spare", "Waterfall Spare", "Hotland Spare"):
            self.assertNotIn(area_spare, pool_names)


class TestNeutralOptionConflicts(UndertaleTestBase):
    options = {
        "route_required": "neutral",
        "kill_sanity": "locked",
        "kill_sanity_pack_size": 5,
        "rando_love": True,
        "rando_stats": True,
        "love_reduction_traps": 10,
        "max_hp_reduction_traps": 5,
        "atk_reduction_traps": 5,
        "def_reduction_traps": 5,
        "accessibility": "full",
    }

    def test_genocide_only_options_forced_off(self) -> None:
        self.assertEqual(self.world.options.kill_sanity.value, 0)
        self.assertEqual(self.world.options.kill_sanity_pack_size.value, 100)
        self.assertEqual(self.world.options.rando_love.value, 0)
        self.assertEqual(self.world.options.rando_stats.value, 0)

        location_names = {loc.name for loc in self.multiworld.get_locations(self.player)}
        self.assertFalse(any(" Kill " in name for name in location_names))
        for prefix in ("LOVE ", "ATK ", "HP ", "DEF "):
            self.assertFalse(any(name.startswith(prefix) for name in location_names))

        pool_names = [item.name for item in self.multiworld.itempool]
        for item_name in (
            "LOVE",
            "ATK Up",
            "HP Up",
            "DEF Up",
            "LOVE Reduction Trap",
            "Max HP Reduction Trap",
            "ATK Reduction Trap",
            "DEF Reduction Trap",
        ):
            self.assertNotIn(item_name, pool_names)


class TestPacifistOptionConflicts(UndertaleTestBase):
    options = {
        "route_required": "pacifist",
        "kill_sanity": "unlocked",
        "rando_love": True,
        "rando_stats": True,
        "accessibility": "full",
    }

    def test_genocide_only_options_forced_off(self) -> None:
        self.assertEqual(self.world.options.kill_sanity.value, 0)
        self.assertEqual(self.world.options.rando_love.value, 0)
        self.assertEqual(self.world.options.rando_stats.value, 0)


class TestDoorLockCapNeutral(UndertaleTestBase):
    options = {
        "route_required": "neutral",
        "door_locks": "maximum",
        "accessibility": "full",
    }

    def test_neutral_door_lock_cap(self) -> None:
        self.assertEqual(len(self.world.all_door_locks), 213)
        for door in self.world.all_door_locks:
            left, right = door.split(" <-> ")
            self.assertNotIn(left, neutral_missing_rooms)
            self.assertNotIn(right, neutral_missing_rooms)

        location_names = {loc.name for loc in self.multiworld.get_locations(self.player)}
        pool_names = {item.name for item in self.multiworld.itempool}
        for door in self.world.all_door_locks:
            self.assertIn("Approach Door " + door, location_names)
            self.assertIn("Door Unlock - " + door, pool_names)


class TestDoorLockCapGenocide(UndertaleTestBase):
    options = {
        "route_required": "genocide",
        "door_locks": "maximum",
        "accessibility": "full",
    }

    def test_genocide_door_lock_cap(self) -> None:
        self.assertEqual(len(self.world.all_door_locks), 201)
        for door in self.world.all_door_locks:
            left, right = door.split(" <-> ")
            self.assertNotIn(left, genocide_missing_rooms)
            self.assertNotIn(right, genocide_missing_rooms)


class TestDoorLockCapPacifist(UndertaleTestBase):
    options = {
        "route_required": "pacifist",
        "door_locks": "maximum",
        "accessibility": "full",
    }

    def test_pacifist_door_lock_cap(self) -> None:
        self.assertEqual(len(self.world.all_door_locks), 217)


class TestDoorLockMandatoryAndExcluded(UndertaleTestBase):
    options = {
        "route_required": "neutral",
        "door_locks": 10,
        "mandatory_door_locks": ["room_ruins1 <-> room_ruins2"],
        "excluded_door_locks": ["room_ruins2 <-> room_ruins3"],
        "accessibility": "full",
    }

    def test_mandatory_and_excluded_doors(self) -> None:
        self.assertEqual(len(self.world.all_door_locks), 11)
        self.assertIn("room_ruins1 <-> room_ruins2", self.world.all_door_locks)
        self.assertNotIn("room_ruins2 <-> room_ruins3", self.world.all_door_locks)


class TestTrapCountsAndHubShopOverflow(UndertaleTestBase):
    options = {
        "route_required": "genocide",
        "rando_love": True,
        "rando_stats": True,
        "ice_traps": 10,
        "love_reduction_traps": 56,
        "max_hp_reduction_traps": 24,
        "atk_reduction_traps": 24,
        "def_reduction_traps": 15,
        "bonus_locations": False,
        "accessibility": "full",
    }

    def test_exact_trap_counts_and_hub_shop_expansion(self) -> None:
        pool_names = [item.name for item in self.multiworld.itempool]
        self.assertEqual(pool_names.count("Ice Trap"), 10)
        self.assertEqual(pool_names.count("LOVE Reduction Trap"), 56)
        self.assertEqual(pool_names.count("Max HP Reduction Trap"), 24)
        self.assertEqual(pool_names.count("ATK Reduction Trap"), 24)
        self.assertEqual(pool_names.count("DEF Reduction Trap"), 15)

        location_names = {loc.name for loc in self.multiworld.get_locations(self.player)}
        self.assertIn("Hub Shop 1", location_names)


class TestCustomKillCountsAndPacks(UndertaleTestBase):
    options = {
        "route_required": "genocide",
        "kill_sanity": "locked",
        "kill_sanity_pack_size": 4,
        "ruins_kill_count": 10,
        "snowdin_kill_count": 8,
        "waterfall_kill_count": 12,
        "hotland_kill_count": 25,
        "accessibility": "full",
    }

    def test_custom_kill_locations_and_population_packs(self) -> None:
        location_names = {loc.name for loc in self.multiworld.get_locations(self.player)}
        self.assertEqual(sum(1 for name in location_names if name.startswith("Ruins Kill ")), 10)
        self.assertEqual(sum(1 for name in location_names if name.startswith("Snowdin Kill ")), 8)
        self.assertEqual(sum(1 for name in location_names if name.startswith("Waterfall Kill ")), 12)
        self.assertEqual(sum(1 for name in location_names if name.startswith("Hotland Kill ")), 25)

        pool_names = [item.name for item in self.multiworld.itempool]
        self.assertEqual(pool_names.count("Ruins Population Pack"), 3)
        self.assertEqual(pool_names.count("Snowdin Population Pack"), 2)
        self.assertEqual(pool_names.count("Waterfall Population Pack"), 3)
        self.assertEqual(pool_names.count("Hotland Population Pack"), 7)


class TestGameplayOptions(UndertaleTestBase):
    options = {
        "rando_fight_button": True,
        "monster_randomization": True,
        "hub_shop_minimum": 6,
        "starting_gold": 75,
        "starting_fun": 65,
        "procedural_spell_amount": 8,
        "balance_procedural_spells": True,
    }

    def test_gameplay_slot_data(self) -> None:
        slot = self.world.fill_slot_data()
        self.assertEqual((slot["starting_gold"], slot["starting_fun"]), (75, 65))
        self.assertEqual(sum(item.name == "FIGHT" for item in self.multiworld.itempool), 1)
        self.assertGreaterEqual(slot["hub_shop_count"], 6)
        mapping = slot["Monster Encounters"]
        self.assertCountEqual([base for base, _ in mapping], [replacement for _, replacement in mapping])
        self.assertEqual(mapping, self.world.fill_slot_data()["Monster Encounters"])
        self.assertEqual(len(slot["Procedural_Spells"]), 8)
        for primary, secondary, _, tp_cost, *_ in slot["Procedural_Spells"]:
            self.assertNotEqual(primary, secondary)
            self.assertNotIn("self_defense_reduction", (primary, secondary))
            self.assertGreaterEqual(tp_cost, 25)
