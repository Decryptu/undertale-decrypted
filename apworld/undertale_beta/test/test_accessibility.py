from . import UndertaleTestBase


class TestFullAccessibilityStartingSnowdin(UndertaleTestBase):
    options = {
        "route_required": "neutral",
        "starting_area": "snowdin",
        "accessibility": "full",
    }


class TestFullAccessibilityStartingWaterfall(UndertaleTestBase):
    options = {
        "route_required": "neutral",
        "starting_area": "waterfall",
        "accessibility": "full",
    }


class TestFullAccessibilityStartingHotland(UndertaleTestBase):
    options = {
        "route_required": "neutral",
        "starting_area": "hotland",
        "accessibility": "full",
    }


class TestFullAccessibilityStartingAll(UndertaleTestBase):
    options = {
        "route_required": "neutral",
        "starting_area": "all",
        "accessibility": "full",
    }


class TestFullAccessibilityStartingNone(UndertaleTestBase):
    options = {
        "route_required": "neutral",
        "starting_area": "none",
        "accessibility": "full",
    }


class TestFullAccessibilityPacifistSoulsAndSpareSanity(UndertaleTestBase):
    options = {
        "route_required": "pacifist",
        "rando_item_button": True,
        "rando_jump": True,
        "rando_shoot": True,
        "rando_strings": True,
        "rando_shield": True,
        "prog_armor": True,
        "prog_weapons": True,
        "spare_sanity": "locked",
        "spare_sanity_max": 6,
        "spare_sanity_pack_size": 2,
        "accessibility": "full",
    }


class TestFullAccessibilityGenocideNoEquips(UndertaleTestBase):
    options = {
        "route_required": "genocide",
        "no_equips": True,
        "only_flakes": True,
        "sans_req_inv_tier": 0,
        "undying_req_atk": 10,
        "undying_req_def": 10,
        "rando_love": True,
        "rando_stats": True,
        "accessibility": "full",
    }


class TestFullAccessibilityAllRoutesChaos(UndertaleTestBase):
    options = {
        "route_required": "all_routes",
        "bonus_locations": True,
        "key_hunt": True,
        "rando_dog_residue": True,
        "rando_item_button": True,
        "rando_jump": True,
        "rando_shoot": True,
        "rando_strings": True,
        "rando_shield": True,
        "rando_love": True,
        "rando_stats": True,
        "kill_sanity": "locked",
        "spare_sanity": "locked",
        "spare_sanity_max": 5,
        "door_locks": 25,
        "procedural_spell_amount": 5,
        "accessibility": "full",
    }
