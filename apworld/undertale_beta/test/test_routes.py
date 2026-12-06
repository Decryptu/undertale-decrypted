from . import UndertaleTestBase


class TestNeutralRoute(UndertaleTestBase):
    options = {
        "route_required": "neutral",
        "accessibility": "full",
    }

    def test_goal_requires_home_keys_and_asgore_gear(self) -> None:
        self.assertBeatable(False)

        self.collect_by_name(["Left Home Key", "Right Home Key"])
        self.assertBeatable(False)

        self.collect_by_name(["Worn Dagger", "Heart Locket"])
        self.assertBeatable(True)

        self.remove_by_name("Left Home Key")
        self.assertBeatable(False)

    def test_route_specific_locations_excluded(self) -> None:
        location_names = {loc.name for loc in self.multiworld.get_locations(self.player)}
        for name in ("Popato Chisps Machine", "Papyrus Hangout", "Undyne Cook-off", "Alphys Date"):
            self.assertNotIn(name, location_names)
        for name in ("LOVE 2", "ATK 2", "HP 2", "DEF 5", "Ruins Kill 1"):
            self.assertNotIn(name, location_names)

    def test_dog_residue_locked_by_default(self) -> None:
        loc = self.multiworld.get_location("Deploy Dog at Artifact", self.player)
        self.assertIsNotNone(loc.item)
        self.assertEqual(loc.item.name, "Dog Residue")
        self.assertTrue(loc.locked)


class TestPacifistRoute(UndertaleTestBase):
    options = {
        "route_required": "pacifist",
        "accessibility": "full",
    }

    def test_goal_requires_throne_and_true_lab(self) -> None:
        self.assertBeatable(False)

        self.collect_by_name(["Left Home Key", "Right Home Key"])
        self.assertTrue(self.can_reach_region("room_castle_throneroom"))
        self.assertBeatable(False)

        required_chain = [
            "Snowdin Key",
            "Waterfall Key",
            "Hotland Key",
            "Complete Skeleton",
            "Fish",
            "Undyne Letter",
            "DT Extractor",
        ]
        self.collect_by_name(required_chain)
        self.assertBeatable(True)

        for item_name in ("Left Home Key", "Complete Skeleton", "Fish", "Undyne Letter", "DT Extractor"):
            with self.subTest(missing=item_name):
                self.remove_by_name(item_name)
                self.assertBeatable(False)
                self.collect_by_name(item_name)
                self.assertBeatable(True)


class TestGenocideRoute(UndertaleTestBase):
    options = {
        "route_required": "genocide",
        "accessibility": "full",
    }

    def test_goal_requires_keys_and_sans_requirements(self) -> None:
        self.assertBeatable(False)

        self.collect_by_name(["Left Home Key", "Right Home Key"])
        self.assertBeatable(False)

        self.collect_by_name(["Hotland Key", "Cloudy Glasses"])
        self.assertBeatable(True)

        self.remove_by_name("Cloudy Glasses")
        self.assertBeatable(False)

        self.collect_by_name("Cloudy Glasses")
        self.remove_by_name("Hotland Key")
        self.assertBeatable(False)


class TestAllRoutes(UndertaleTestBase):
    options = {
        "route_required": "all_routes",
        "accessibility": "full",
    }

    def test_goal_requires_all_route_conditions(self) -> None:
        self.assertBeatable(False)

        base_items = [
            "Left Home Key",
            "Right Home Key",
            "Snowdin Key",
            "Waterfall Key",
            "Hotland Key",
            "Complete Skeleton",
            "Fish",
            "Undyne Letter",
            "DT Extractor",
            "Real Knife",
            "The Locket",
        ]
        self.collect_by_name(base_items)
        # Still missing Sans INV tier requirement (Cloudy Glasses / Torn Notebook / temy armor)
        self.assertBeatable(False)

        self.collect_by_name("Cloudy Glasses")
        self.assertBeatable(True)

        self.remove_by_name("DT Extractor")
        self.assertBeatable(False)


class TestKeyHuntGoal(UndertaleTestBase):
    options = {
        "route_required": "neutral",
        "key_hunt": True,
        "key_pieces": 5,
        "extra_key_pieces": 2,
        "accessibility": "full",
    }

    def test_key_pieces_replace_home_keys(self) -> None:
        pool_names = [item.name for item in self.multiworld.itempool]
        self.assertNotIn("Left Home Key", pool_names)
        self.assertNotIn("Right Home Key", pool_names)
        self.assertEqual(pool_names.count("Key Piece"), 7)

        self.collect_by_name(["Worn Dagger", "Heart Locket"])
        pieces = self.get_items_by_name("Key Piece")
        self.collect(pieces[:4])
        self.assertBeatable(False)

        self.collect(pieces[4])
        self.assertBeatable(True)


class TestRandomizeDogResidue(UndertaleTestBase):
    options = {
        "route_required": "neutral",
        "rando_dog_residue": True,
        "accessibility": "full",
    }

    def test_dog_residue_in_pool_and_gates_shops(self) -> None:
        loc = self.multiworld.get_location("Deploy Dog at Artifact", self.player)
        self.assertIsNone(loc.item)
        self.assertFalse(loc.locked)

        pool_names = [item.name for item in self.multiworld.itempool]
        self.assertEqual(pool_names.count("Dog Residue"), 1)

        self.collect_by_name("Waterfall Key")
        self.assertFalse(self.can_reach_location("Gerson Shop 1"))

        self.collect_by_name("Dog Residue")
        self.assertTrue(self.can_reach_location("Gerson Shop 1"))
