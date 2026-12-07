import asyncio
import os
import tempfile
import unittest
from types import SimpleNamespace

from . import UndertaleTestBase


class TestEntranceRandoNeutral(UndertaleTestBase):
    options = {
        "route_required": "neutral",
        "entrance_rando": True,
        "accessibility": "full",
    }

    def test_coupled_pairings_and_hub_preserved(self) -> None:
        slot_data = self.world.fill_slot_data()
        self.assertTrue(slot_data["entrance_rando"])
        pairings = [tuple(pair) for pair in slot_data["Entrance Rando"]]
        self.assertGreater(len(pairings), 300)
        pairing_set = set(pairings)
        for src, dst in pairings:
            self.assertIn((dst, src), pairing_set)
            self.assertNotIn("room_area1", src.split(" -> "))
            self.assertNotIn("room_area1", dst.split(" -> "))
        # Hub exits still lead to their vanilla starting rooms.
        self.assertEqual(
            self.multiworld.get_entrance("room_area1 -> room_area1_2", self.player).connected_region.name,
            "room_area1_2",
        )
        self.assertEqual(
            self.multiworld.get_entrance("room_area1 -> room_tundra1", self.player).connected_region.name,
            "room_tundra1",
        )


class TestEntranceRandoPacifist(UndertaleTestBase):
    options = {
        "route_required": "pacifist",
        "entrance_rando": True,
        "accessibility": "full",
    }

    def test_pacifist_er_generates(self) -> None:
        slot_data = self.world.fill_slot_data()
        self.assertTrue(slot_data["entrance_rando"])
        self.assertGreater(len(slot_data["Entrance Rando"]), 400)


class TestEntranceRandoGenocide(UndertaleTestBase):
    options = {
        "route_required": "genocide",
        "entrance_rando": True,
        "accessibility": "full",
    }

    def test_genocide_er_generates(self) -> None:
        slot_data = self.world.fill_slot_data()
        self.assertTrue(slot_data["entrance_rando"])
        self.assertGreater(len(slot_data["Entrance Rando"]), 350)


class TestEntranceRandoAllRoutes(UndertaleTestBase):
    options = {
        "route_required": "all_routes",
        "entrance_rando": True,
        "accessibility": "full",
    }

    def test_all_routes_er_generates(self) -> None:
        slot_data = self.world.fill_slot_data()
        self.assertTrue(slot_data["entrance_rando"])
        self.assertGreater(len(slot_data["Entrance Rando"]), 400)


class TestEntranceRandoDisablesDoorLocks(UndertaleTestBase):
    options = {
        "route_required": "neutral",
        "entrance_rando": True,
        "door_locks": 25,
        "mandatory_door_locks": ["room_ruins1 <-> room_ruins2"],
        "accessibility": "full",
    }

    def test_door_locks_forced_off_with_entrance_rando(self) -> None:
        self.assertEqual(self.world.options.door_locks.value, 0)
        self.assertEqual(len(self.world.all_door_locks), 0)
        location_names = {loc.name for loc in self.multiworld.get_locations(self.player)}
        self.assertFalse(any(name.startswith("Approach Door ") for name in location_names))
        pool_names = {item.name for item in self.multiworld.itempool}
        self.assertFalse(any(name.startswith("Door Unlock - ") for name in pool_names))


class TestGiftingOption(UndertaleTestBase):
    options = {
        "route_required": "neutral",
        "gifting": True,
        "accessibility": "full",
    }

    def test_gifting_slot_data(self) -> None:
        slot_data = self.world.fill_slot_data()
        self.assertTrue(slot_data["gifting"])


class TestGiftingClientHelpers(unittest.TestCase):
    def test_pick_gift_recipient_and_pop_gift(self) -> None:
        from ..UndertaleClient import pick_gift_recipient, pop_gift

        sent_msgs = []

        async def fake_send_msgs(msgs):
            sent_msgs.extend(msgs)

        with tempfile.TemporaryDirectory() as tmpdir:
            ctx = SimpleNamespace(
                slot=1,
                team=0,
                player_names={0: "Archipelago", 1: "Frisk", 2: "Papyrus", 3: "Sans"},
                motherbox_key="Giftboxes;0",
                giftbox_key="Giftbox;0;1",
                save_game_folder=tmpdir,
                stored_data={
                    "Giftboxes;0": {
                        "2": {"IsOpen": True, "AcceptsAnyGift": False, "DesiredTraits": ["Heal"]},
                        "3": {"IsOpen": False, "AcceptsAnyGift": True, "DesiredTraits": []},
                    },
                    "Giftbox;0;1": {
                        "gift_trap": {"Traits": [{"Trait": "Trap"}]},
                        "gift_speed": {"Traits": [{"Trait": "Speed"}]},
                        "gift_food": {"Traits": [{"Trait": "Food", "Quality": 1.0}]},
                    },
                },
                send_msgs=fake_send_msgs,
            )

            # Sending to an open compatible player pushes to Giftbox;0;2.
            asyncio.run(pick_gift_recipient(ctx, "1]:::[Papyrus"))
            self.assertTrue(any(msg.get("key") == "Giftbox;0;2" for msg in sent_msgs))

            # Sending to a closed player writes fail.gift so the game refunds the item.
            asyncio.run(pick_gift_recipient(ctx, "7]:::[Sans"))
            with open(os.path.join(tmpdir, "fail.gift"), "r", encoding="utf-8") as f:
                self.assertEqual(f.read().strip(), "7")

            # Popping all 3 gifts writes add.gift entries without crashing on missing Quality.
            for _ in range(3):
                asyncio.run(pop_gift(ctx))
            with open(os.path.join(tmpdir, "add.gift"), "r", encoding="utf-8") as f:
                lines = [line.strip() for line in f if line.strip()]
            self.assertEqual(len(lines), 3)
            self.assertIn("trap", lines)
            self.assertIn("41", lines)
