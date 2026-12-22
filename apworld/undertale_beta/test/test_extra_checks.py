from BaseClasses import CollectionState
from Fill import distribute_items_restrictive

from ..er_data import genocide_missing_rooms, neutral_missing_rooms
from ..Items import boons, chaos_traps
from ..Locations import (
    EVENT_LOCATIONS, LANDMARK_LOCATIONS, MINI_BOSS_LOCATIONS, MONSTER_LOCATIONS, MONSTER_ROOMS, SAVE_POINT_LOCATIONS, VISIT_LOCATIONS, advancement_table,
)
from ..Rules import _undertale_return_reachable_def
from . import UndertaleTestBase


class ExtraChecksBase(UndertaleTestBase):
    def location_names(self) -> set[str]:
        return {location.name for location in self.multiworld.get_locations(self.player)}


class TestExtraChecksOffByDefault(ExtraChecksBase):
    def test_no_optional_locations(self) -> None:
        optional = SAVE_POINT_LOCATIONS | MINI_BOSS_LOCATIONS | MONSTER_LOCATIONS | VISIT_LOCATIONS
        self.assertFalse(optional & self.location_names())
        self.assertNotIn("Music", self.world.fill_slot_data())

    def test_every_event_has_a_location(self) -> None:
        self.assertEqual(set(EVENT_LOCATIONS.values()),
                         SAVE_POINT_LOCATIONS | MINI_BOSS_LOCATIONS | MONSTER_LOCATIONS | VISIT_LOCATIONS)
        self.assertTrue(set(EVENT_LOCATIONS.values()) <= set(advancement_table))


class TestNeutralExtraChecks(ExtraChecksBase):
    options = {
        "route_required": "neutral",
        "save_point_checks": True,
        "mini_boss_checks": True,
        "exploration_checks": "landmarks",
        "chaos_traps": 7,
        "chaos_trap_types": ["reverse", "blackout"],
        "music_shuffle": True,
        "rando_strings": True,
        "accessibility": "full",
    }

    def test_locations_and_traps(self) -> None:
        names = self.location_names()
        self.assertTrue(SAVE_POINT_LOCATIONS | MINI_BOSS_LOCATIONS | LANDMARK_LOCATIONS <= names)
        self.assertFalse((VISIT_LOCATIONS - LANDMARK_LOCATIONS) & names)
        traps = [item.name for item in self.multiworld.itempool if item.name in chaos_traps.values()]
        self.assertEqual(len(traps), 7)
        self.assertTrue(set(traps) <= {"Reverse Trap", "Blackout Trap"})

    def test_muffet_needs_strings(self) -> None:
        self.collect_all_but(["Loose Strings"])
        self.assertFalse(self.can_reach_location("Muffet Encounter"))
        self.collect_by_name("Loose Strings")
        self.assertTrue(self.can_reach_location("Muffet Encounter"))

    def test_music_is_a_shuffle(self) -> None:
        music = self.world.fill_slot_data()["Music"]
        self.assertEqual(sorted(old for old, _ in music), sorted(new for _, new in music))
        self.assertEqual(music, self.world.fill_slot_data()["Music"])


class TestGenocideExtraChecks(ExtraChecksBase):
    options = {
        "route_required": "genocide",
        "save_point_checks": True,
        "mini_boss_checks": True,
        "monster_checks": True,
        "exploration_checks": "all_rooms",
        "love_reduction_traps": 5,
        "atk_reduction_traps": 5,
        "mandatory_door_locks": ["room_tundra_sanshouse <-> room_tundra_paproom"],
        "accessibility": "full",
    }

    def test_unreachable_rooms_are_left_out(self) -> None:
        for location in self.multiworld.get_locations(self.player):
            if location.name in SAVE_POINT_LOCATIONS | VISIT_LOCATIONS:
                self.assertNotIn(location.parent_region.name, genocide_missing_rooms)
        self.assertFalse(MONSTER_LOCATIONS & self.location_names())
        guards = self.multiworld.get_location("Royal Guards Encounter", self.player)
        self.assertEqual(guards.parent_region.name, "room_fire_turn")
        self.assertEqual(self.world.all_door_locks, [])

    def test_stat_traps_need_their_option(self) -> None:
        pool = {item.name for item in self.multiworld.itempool}
        self.assertNotIn("LOVE Reduction Trap", pool)
        self.assertNotIn("ATK Reduction Trap", pool)


class TestExtraChecksWithEntranceRando(ExtraChecksBase):
    options = {
        "route_required": "neutral",
        "entrance_rando": True,
        "mini_boss_checks": True,
        "exploration_checks": "all_rooms",
        "accessibility": "full",
    }

    def test_neutral_rooms(self) -> None:
        self.assertFalse({f"Visit {room}" for room in neutral_missing_rooms} & self.location_names())


class TestEntranceRandoStart(ExtraChecksBase):
    """These seeds used to open on rooms without a single check, so they could not be filled."""
    options = {"route_required": "neutral", "entrance_rando": True}
    auto_construct = False

    def test_start_has_checks(self) -> None:
        for seed in (231, 290, 327, 355):
            with self.subTest(seed=seed):
                self.world_setup(seed)
                state = CollectionState(self.multiworld)
                self.assertGreaterEqual(
                    sum(location.can_reach(state) for location in self.multiworld.get_unfilled_locations(self.player)), 3)
                distribute_items_restrictive(self.multiworld)
                self.assertBeatable(True)


class TestMonsterChecks(ExtraChecksBase):
    options = {"route_required": "pacifist", "monster_checks": True, "accessibility": "full"}

    def test_all_but_gyftrot(self) -> None:
        self.assertEqual(MONSTER_LOCATIONS - self.location_names(), {"Meet Gyftrot"})

    def test_monsters_need_their_rooms(self) -> None:
        self.assertTrue(self.can_reach_location("Meet Froggit"))
        self.assertFalse(self.can_reach_location("Meet Whimsalot"))
        self.collect_by_name("Snowdin Key")
        self.assertTrue(self.can_reach_location("Meet Snowdrake"))


class TestShuffledMonsterChecks(ExtraChecksBase):
    options = {
        "route_required": "neutral",
        "monster_checks": True,
        "monster_randomization": True,
        "accessibility": "full",
    }

    def test_follows_the_shuffle(self) -> None:
        self.assertIn("Meet Gyftrot", self.location_names())
        shuffled = dict(self.world.fill_slot_data()["Monster Encounters"])
        self.assertEqual(shuffled, self.world.encounters)
        self.assertEqual(sorted(shuffled), sorted(shuffled.values()))
        self.assertTrue(all(room in self.multiworld.regions.region_cache[self.player] for room in MONSTER_ROOMS))


class TestBoons(ExtraChecksBase):
    options = {"route_required": "neutral", "boon_percentage": 100, "boon_types": ["swift", "repel"],
               "exploration_checks": "landmarks"}

    def test_filler_is_boons(self) -> None:
        added = {self.world.get_filler_item_name() for _ in range(50)}
        self.assertEqual(added, {"Swift Steps", "Monster Repel"})
        pool = {item.name for item in self.multiworld.itempool}
        self.assertTrue(added <= pool)
        self.assertFalse({boons["full_heal"], boons["lucky_gold"]} & pool)


class TestBoonsWithOnlyFlakes(ExtraChecksBase):
    options = {"boon_percentage": 100, "only_flakes": True}

    def test_flakes_win(self) -> None:
        self.assertEqual(self.world.get_filler_item_name(), "Temmie Flakes")


class TestStartingLove(ExtraChecksBase):
    options = {"route_required": "genocide", "rando_love": True}

    def test_defense_counts_the_starting_level(self) -> None:
        state = CollectionState(self.multiworld)
        love = self.world.create_item("LOVE")
        for _ in range(3):
            state.collect(love, True)
        self.assertEqual(_undertale_return_reachable_def(state, self.world, self.player, 1), 10)
        state.collect(love, True)
        self.assertEqual(_undertale_return_reachable_def(state, self.world, self.player, 1), 11)
