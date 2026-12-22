# Ported from jonloveslegos/Archipelago, worlds/undertale_beta/Locations.py
# at d761399d82480452e3c1c5a420079eef1e18d065 (release undertale-beta-2.0.0-3.2-fix), MIT License.
from BaseClasses import Location
import typing
from .er_data import door_name_list, genocide_missing_rooms, neutral_missing_rooms, undertale_er_regions, \
    classify_room_area


class AdvData(typing.NamedTuple):
    id: typing.Optional[int]
    er_region: str  # entrance rando region
    location_group: str = "region"


class UndertaleAdvancement(Location):
    game: str = "Undertale Beta"


advancement_table = {
    "Snowman Piece": AdvData(79100, "room_tundra6A"),
    "Snowman Piece 2": AdvData(79101, "room_tundra6A"),
    "Snowman Piece 3": AdvData(79102, "room_tundra6A"),
    "Nicecream Snowdin": AdvData(79001, "room_tundra8"),
    "Nicecream Waterfall": AdvData(79002, "room_water_nicecream"),
    "Free Nicecream": AdvData(79003, "room_water_nicecream"),
    "Quiche Bench": AdvData(79004, "room_water5A"),
    "Hidden Tutu": AdvData(79005, "room_water3A"),
    "Punch Card": AdvData(79006, "room_water_nicecream"),
    "Ballet Shoes": AdvData(79007, "room_water_shoe"),
    "Instant Noodles": AdvData(79008, "room_fire_lab1"),
    "Burnt Pan": AdvData(79009, "room_fire6A"),
    "Stained Apron": AdvData(79010, "room_fire_apron"),
    "Core Top-Left Trash Can": AdvData(79011, "room_fire_core_treasureleft"),
    "New Home Present 1": AdvData(79012, "room_asrielroom_final"),
    "New Home Present 2": AdvData(79013, "room_asrielroom_final"),
    "Monster Candy Bowl 1": AdvData(79014, "room_ruins7A"),
    "Monster Candy Bowl 2": AdvData(79015, "room_ruins7A"),
    "Monster Candy Bowl 3": AdvData(79016, "room_ruins7A"),
    "Monster Candy Bowl 4": AdvData(79017, "room_ruins7A"),
    "Left Spider Bake Sale": AdvData(79018, "room_ruins12B"),
    "Right Spider Bake Sale": AdvData(79019, "room_ruins12B"),
    "Faded Ribbon": AdvData(79020, "room_ruins14"),
    "Toy Knife": AdvData(79021, "room_ruins18OLD"),
    "B.Scotch Pie": AdvData(79022, "room_asrielroom"),
    "Astronaut Food 1": AdvData(79023, "room_water_trashzone2"),
    "Astronaut Food 2": AdvData(79024, "room_water_trashzone2"),
    "Sans Hot Dog Sale 1": AdvData(79026, "room_fire_hotdog"),
    "Sans Hot Cat Sale": AdvData(79027, "room_fire_hotdog"),
    "Sans Hot Dog Sale 2": AdvData(79028, "room_fire_hotdog"),
    "Sans Hot Dog Sale 3": AdvData(79029, "room_fire_hotdog"),
    "Sans Hot Dog Sale 4": AdvData(79030, "room_fire_hotdog"),
    "Popato Chisps Machine": AdvData(79031, "room_fire_lab1"),
    "Hotel Door Hush Puppy": AdvData(79032, "room_fire_hoteldoors"),
    "Undyne Letter": AdvData(79033, "room_tundra_town"),
    "Snowdin Shop 1": AdvData(79034, "room_shop1"),
    "Snowdin Shop 2": AdvData(79035, "room_shop1"),
    "Snowdin Shop 3": AdvData(79036, "room_shop1"),
    "Snowdin Shop 4": AdvData(79037, "room_shop1"),
    "Gerson Shop 1": AdvData(79038, "room_shop2"),
    "Gerson Shop 2": AdvData(79039, "room_shop2"),
    "Gerson Shop 3": AdvData(79040, "room_shop2"),
    "Gerson Shop 4": AdvData(79041, "room_shop2"),
    "Bratty Catty Shop 1": AdvData(79042, "room_shop3"),
    "Bratty Catty Shop 2": AdvData(79043, "room_shop3"),
    "Bratty Catty Shop 3": AdvData(79044, "room_shop3"),
    "Bratty Catty Shop 4": AdvData(79045, "room_shop3"),
    "Burgerpants Shop 1": AdvData(79046, "room_shop4"),
    "Burgerpants Shop 2": AdvData(79047, "room_shop4"),
    "Burgerpants Shop 3": AdvData(79048, "room_shop4"),
    "Burgerpants Shop 4": AdvData(79049, "room_shop4"),
    "Temmie Shop 1": AdvData(79050, "room_shop5"),
    "Temmie Shop 2": AdvData(79051, "room_shop5"),
    "Temmie Shop 3": AdvData(79052, "room_shop5"),
    "Temmie Shop 4": AdvData(79053, "room_shop5"),
    "Papyrus Hangout": AdvData(79056, "room_tundra_town"),
    "Undyne Cook-off": AdvData(79057, "room_water_undyneyard"),
    "Mettaton Fight": AdvData(79062, "room_fire_core_metttest"),
    "Alphys Date": AdvData(79063, "room_fire_prelab"),
    "Left New Home Key": AdvData(79064, "room_kitchen_final"),
    "Right New Home Key": AdvData(79065, "room_asghouse3"),
    "Toriel Fight": AdvData(79066, "room_basement4"),
    "Papyrus Fight": AdvData(79067, "room_fogroom"),
    "Undyne Fight": AdvData(79068, "room_water20"),
    "Hapstablook Diary 1": AdvData(79070, "room_water_hapstablook"),
    "Hapstablook Diary 2": AdvData(79071, "room_water_hapstablook"),
    "Hapstablook Diary 3": AdvData(79072, "room_water_hapstablook"),
    "Hapstablook Diary 4": AdvData(79073, "room_water_hapstablook"),
    "Hapstablook Diary 5": AdvData(79074, "room_water_hapstablook"),
    "Hapstablook Diary 6": AdvData(79075, "room_water_hapstablook"),
    "Ruins Colored Lever Fall Room": AdvData(79076, "room_ruins15E"),
    "Ruins Toriel's Room": AdvData(79077, "room_torielroom"),
    "Ruins Toriel's Kitchen": AdvData(79078, "room_kitchen"),
    "Snowdin Forest Fishing Rod": AdvData(79079, "room_tundra3A"),
    "Snowdin Forest Dog Smell Rating Station": AdvData(79080, "room_tundra8A"),
    "Snowdin Forest Sliding Puzzle Fall Room": AdvData(79081, "room_tundra_icehole"),
    "Snowdin Town Inn": AdvData(79082, "room_tundra_inn"),
    "Snowdin Town Grillby's": AdvData(79083, "room_tundra_grillby"),
    "Snowdin Town Librarby": AdvData(79084, "room_tundra_library"),
    "Waterfall Piano Puzzle": AdvData(79085, "room_water_dogroom"),
    "Waterfall Napstablook's House": AdvData(79086, "room_water_blookhouse"),
    "Hotland Upper Lab Room": AdvData(79087, "room_fire_lab2"),
    "Hotland Resort Restaurant": AdvData(79088, "room_fire_restaurant"),
    "Snowdin Forest Mysterious Door": AdvData(79089, "room_icecave1"),
    "Core Alphys 'Other Way' Encounter Room": AdvData(79090, "room_fire_core_freebattle"),
    "Core Room Right Of Elevator": AdvData(79091, "room_fire_core2"),
    "Ruins Invisible Crack Maze": AdvData(79092, "room_ruins10"),
    "New Home Asgore's Room": AdvData(79093, "room_asgoreroom"),
    "Snowdin Town Near Icewolf": AdvData(79094, "room_tundra_town2"),
    "Waterfall On Rock Waterfall Bridge": AdvData(79095, "room_water3"),
    "Waterfall At Snail Farm": AdvData(79096, "room_water_farm"),
    "Hotland At Resort Doors": AdvData(79097, "room_fire_hoteldoors"),
    "New Home At Coffins": AdvData(79098, "room_castle_coffins2"),
    "LOVE 2": AdvData(79902, "???"),
    "LOVE 3": AdvData(79903, "???"),
    "LOVE 4": AdvData(79904, "???"),
    "LOVE 5": AdvData(79905, "???"),
    "LOVE 6": AdvData(79906, "???"),
    "LOVE 7": AdvData(79907, "???"),
    "LOVE 8": AdvData(79908, "???"),
    "LOVE 9": AdvData(79909, "???"),
    "LOVE 10": AdvData(79910, "???"),
    "LOVE 11": AdvData(79911, "???"),
    "LOVE 12": AdvData(79912, "???"),
    "LOVE 13": AdvData(79913, "???"),
    "LOVE 14": AdvData(79914, "???"),
    "LOVE 15": AdvData(79915, "???"),
    "LOVE 16": AdvData(79916, "???"),
    "LOVE 17": AdvData(79917, "???"),
    "LOVE 18": AdvData(79918, "???"),
    "LOVE 19": AdvData(79919, "???"),
    "LOVE 20": AdvData(79920, "???"),
    "ATK 2": AdvData(79800, "???"),
    "ATK 3": AdvData(79801, "???"),
    "ATK 4": AdvData(79802, "???"),
    "ATK 5": AdvData(79803, "???"),
    "ATK 6": AdvData(79804, "???"),
    "ATK 7": AdvData(79805, "???"),
    "ATK 8": AdvData(79806, "???"),
    "ATK 9": AdvData(79807, "???"),
    "ATK 10": AdvData(79808, "???"),
    "ATK 11": AdvData(79809, "???"),
    "ATK 12": AdvData(79810, "???"),
    "ATK 13": AdvData(79811, "???"),
    "ATK 14": AdvData(79812, "???"),
    "ATK 15": AdvData(79813, "???"),
    "ATK 16": AdvData(79814, "???"),
    "ATK 17": AdvData(79815, "???"),
    "ATK 18": AdvData(79816, "???"),
    "ATK 19": AdvData(79817, "???"),
    "ATK 20": AdvData(79818, "???"),
    "DEF 5": AdvData(79700, "???"),
    "DEF 9": AdvData(79701, "???"),
    "DEF 13": AdvData(79702, "???"),
    "DEF 17": AdvData(79703, "???"),
    "DEF 20": AdvData(79704, "???"),
    "HP 2": AdvData(79600, "???"),
    "HP 3": AdvData(79601, "???"),
    "HP 4": AdvData(79602, "???"),
    "HP 5": AdvData(79603, "???"),
    "HP 6": AdvData(79604, "???"),
    "HP 7": AdvData(79605, "???"),
    "HP 8": AdvData(79606, "???"),
    "HP 9": AdvData(79607, "???"),
    "HP 10": AdvData(79608, "???"),
    "HP 11": AdvData(79609, "???"),
    "HP 12": AdvData(79610, "???"),
    "HP 13": AdvData(79611, "???"),
    "HP 14": AdvData(79612, "???"),
    "HP 15": AdvData(79613, "???"),
    "HP 16": AdvData(79614, "???"),
    "HP 17": AdvData(79615, "???"),
    "HP 18": AdvData(79616, "???"),
    "HP 19": AdvData(79617, "???"),
    "HP 20": AdvData(79618, "???"),
    "Deploy Dog at Artifact": AdvData(60000, "room_water_dogroom"),
}

for i in range(100):
    advancement_table.__setitem__("Hub Shop " + str(i + 1), AdvData(i + 1, "room_area1"))
    advancement_table.__setitem__("Ruins Spare " + str(i + 1), AdvData(78013+i, "Ruins Grind Rooms"))
    advancement_table.__setitem__("Snowdin Spare " + str(i + 1), AdvData(78113+i, "Snowdin Grind Rooms"))
    advancement_table.__setitem__("Waterfall Spare " + str(i + 1), AdvData(78213+i, "Waterfall Grind Rooms"))
    advancement_table.__setitem__("Hotland Spare " + str(i + 1), AdvData(78313+i, "???"))
    advancement_table.__setitem__("Ruins Kill " + str(i + 1), AdvData(6000+i, "Ruins Grind Rooms"))
    advancement_table.__setitem__("Snowdin Kill " + str(i + 1), AdvData(7000+i, "Snowdin Grind Rooms"))
    advancement_table.__setitem__("Waterfall Kill " + str(i + 1), AdvData(8000+i, "Waterfall Grind Rooms"))
    advancement_table.__setitem__("Hotland Kill " + str(i + 1), AdvData(9000+i, "???"))

for i in range(100,500):
    advancement_table.__setitem__("Hub Shop " + str(i + 1), AdvData(i + 1, "room_area1"))

i = 1
for door in door_name_list:
    advancement_table.__setitem__("Approach Door "+door, AdvData(1000+i, "???"))
    i += 1

# Checks reported by the game as events: "Save <room>", "Boss <name>" and "Visit <room>".
SAVE_POINTS = {
    "room_area1": "Hub",
    "room_ruins1": "Ruins Entrance",
    "room_ruins7": "Ruins Leaf Pile",
    "room_ruins12A": "Ruins Mouse Hole",
    "room_ruins19": "Ruins Home",
    "room_tundra3": "Snowdin Box Road",
    "room_tundra_spaghetti": "Snowdin Spaghetti",
    "room_tundra_lesserdog": "Snowdin Dog House",
    "room_tundra_town": "Snowdin Town",
    "room_water2": "Waterfall Checkpoint",
    "room_water4": "Waterfall Hallway",
    "room_water_savepoint1": "Waterfall Crystal",
    "room_water_preundyne": "Waterfall Bridge",
    "room_water_trashsavepoint": "Waterfall Trash Zone",
    "room_water_friendlyhub": "Waterfall Quiet Area",
    "room_water_temvillage": "Waterfall Temmie Village",
    "room_fire_prelab": "Hotland Laboratory Entrance",
    "room_fire6": "Hotland Magma Chamber",
    "room_fire_savepoint1": "Hotland Core View",
    "room_fire_mewmew2": "Hotland Bad Opinion Zone",
    "room_fire_savepoint2": "Hotland Spider Entrance",
    "room_fire_hotellobby": "Hotland Hotel Lobby",
    "room_fire_core_branch": "Core Branch",
    "room_fire_core_premett": "Core End",
    "room_castle_elevatorout": "Castle Elevator",
    "room_castle_front": "New Home",
    "room_sanscorridor": "Last Corridor",
}

MINI_BOSSES = {
    "Napstablook": "room_ruins12",
    "Doggo": "room_tundra5",
    "Dogamy and Dogaressa": "room_tundra_snowpuzz",
    "Greater Dog": "room_tundra_poffzone",
    "Shyren": "room_water14",
    "Mad Dummy": "room_water_trashzone2",
    "Royal Guards": "room_fire_boysnightout",
    "Muffet": "room_fire_spider",
}
# Within-area encounter pools with equal party sizes, shuffled by Monster Randomization. Scripted and
# route-critical fights are excluded by the call sites in the game patch.
ENCOUNTER_POOLS = (
    (4, 5, 7), (9, 10, 16, 17), (11, 12, 14), (28, 32),
    (40, 43), (42, 54, 55),
    (50, 51, 52), (77, 78, 79),
    (59, 60, 62), (64, 65, 66, 68),
)

# Regular monsters in each battle group a room can start again and again, before any shuffling.
MONSTER_GROUPS = {
    4: ("Froggit",), 5: ("Whimsun",), 6: ("Froggit", "Whimsun"), 7: ("Moldsmal",), 8: ("Moldsmal",),
    9: ("Froggit",), 10: ("Moldsmal",), 11: ("Moldsmal", "Migosp"), 12: ("Migosp", "Vegetoid"), 13: ("Loox",),
    14: ("Loox", "Vegetoid"), 16: ("Vegetoid",), 17: ("Loox",), 18: ("Vegetoid",),
    24: ("Lesser Dog",), 28: ("Gyftrot",), 30: ("Snowdrake",), 32: ("Icecap",), 35: ("Icecap", "Jerry"),
    40: ("Aaron",), 41: ("Temmie",), 42: ("Moldsmal", "Moldbygg"), 43: ("Woshua",), 53: ("Moldsmal",),
    54: ("Woshua", "Aaron"), 55: ("Woshua", "Moldbygg"),
    50: ("Tsunderplane",), 51: ("Vulkin",), 52: ("Pyrope",), 77: ("Tsunderplane", "Vulkin"), 78: ("Pyrope",),
    79: ("Vulkin",),
    59: ("Madjick",), 60: ("Knight Knight",), 62: ("Astigmatism",), 64: ("Whimsalot", "Final Froggit"),
    65: ("Whimsalot", "Astigmatism"), 66: ("Final Froggit", "Astigmatism"), 68: ("Knight Knight", "Madjick"),
}
_CORE_GROUPS = (59, 60, 64, 65, 66, 68)
MONSTER_ROOMS = {
    **dict.fromkeys(("room_ruins7", "room_ruins8", "room_ruins9"), (4, 5)),
    "room_ruins10": (4, 5, 6, 7, 9),
    "room_ruins11": (6, 7, 8, 9, 10),
    **dict.fromkeys(("room_ruins13", "room_ruins14", "room_ruins15A"), (11, 13, 18)),
    **dict.fromkeys(("room_ruins15B", "room_ruins15C", "room_ruins15D"), (11, 12, 13, 16, 17)),
    # Lesser Dog replaces the third encounter of the area, wherever that happens.
    **dict.fromkeys(("room_tundra3", "room_tundra4", "room_tundra6"), (30, 32)),
    "room_tundra_snowpuzz": (24, 35),
    **dict.fromkeys(("room_water5", "room_water6", "room_water12"), (40, 43, 53, 54)),
    **dict.fromkeys(("room_water15", "room_water16", "room_water17"), (41, 54, 55)),
    **dict.fromkeys(("room_fire5", "room_fire6", "room_fire_walkandbranch"), (50, 77, 78)),
    **dict.fromkeys(("room_fire_core_topleft", "room_fire_core_topright", "room_fire_core_bottomright",
                     "room_fire_core_center", "room_fire_core_bridge"), _CORE_GROUPS),
}


# Every monster above, with its area. Gyftrot only shows up reliably when Monster Randomization moves it.
MONSTERS = {
    "Froggit": "Ruins", "Whimsun": "Ruins", "Moldsmal": "Ruins", "Migosp": "Ruins", "Vegetoid": "Ruins", "Loox": "Ruins",
    "Snowdrake": "Snowdin", "Icecap": "Snowdin", "Lesser Dog": "Snowdin", "Jerry": "Snowdin", "Gyftrot": "Snowdin",
    "Aaron": "Waterfall", "Woshua": "Waterfall", "Temmie": "Waterfall", "Moldbygg": "Waterfall",
    "Tsunderplane": "Hotland", "Vulkin": "Hotland", "Pyrope": "Hotland",
    "Final Froggit": "Hotland", "Whimsalot": "Hotland", "Astigmatism": "Hotland", "Madjick": "Hotland",
    "Knight Knight": "Hotland",
}


def monster_rooms(encounters: typing.Mapping[int, int]) -> typing.Dict[str, typing.List[str]]:
    """Rooms where each regular monster keeps showing up, given the shuffled encounter groups."""
    rooms: typing.Dict[str, typing.List[str]] = {}
    for room, groups in MONSTER_ROOMS.items():
        for monster in sorted({name for group in groups for name in MONSTER_GROUPS[encounters.get(group, group)]}):
            rooms.setdefault(monster, []).append(room)
    return rooms


# The Royal Guards wait in another room on the Genocide route.
GENOCIDE_ROYAL_GUARDS_ROOM = "room_fire_turn"

LANDMARKS = {
    "room_ruins7A": "Monster Candy Room",
    "room_ruins12B": "Spider Bake Sale",
    "room_ruins18OLD": "Ruins City Overlook",
    "room_torhouse1": "Toriel's Home",
    "room_ruinsexit": "Ruins Exit",
    "room_tundra3A": "Fishing Spot",
    "room_tundra6A": "Snowman",
    "room_tundra8A": "Dog Smell Rating Station",
    "room_icecave1": "Mysterious Door",
    "room_tundra_dangerbridge": "Gauntlet Bridge",
    "room_tundra_library": "Librarby",
    "room_tundra_grillby": "Grillby's",
    "room_fogroom": "Papyrus's Fog",
    "room_water_nicecream": "Nice Cream Stand",
    "room_water_bird": "Bird That Carries You",
    "room_water_onionsan": "Onionsan",
    "room_water_statue": "Rainy Statue",
    "room_water_dogroom": "Legendary Artifact",
    "room_water_waterfall3": "Castle View",
    "room_water_farm": "Snail Farm",
    "room_water_blookhouse": "Napstablook's House",
    "room_shop2": "Gerson's Shop",
    "room_water_temvillage": "Temmie Village",
    "room_fire_lab1": "Alphys's Lab",
    "room_fire_cookingshow": "Cooking with a Killer Robot",
    "room_fire_sorry": "Art Club Room",
    "room_fire_operatest": "Opera Stage",
    "room_fire_restaurant": "MTT Resort Restaurant",
    "room_shop3": "Bratty and Catty's Alley",
    "room_shop4": "MTT Burger Emporium",
    "room_fire_core1": "CORE Lobby",
    "room_fire_core_warrior": "Warrior's Path",
    "room_fire_core_treasureright": "CORE Right Dead End",
    "room_asghouse1": "Asgore's Home",
    "room_castle_coffins2": "Coffins",
}

# Not offered as visits: the start, console-only rooms and the goal.
_UNVISITED_ROOMS = {"room_area1", "room_dogshrine", "room_castle_finalshoehorn", "room_castle_throneroom"}
VISIT_ROOMS = [
    room for room, data in undertale_er_regions.items()
    if room == data.game_scene and room.startswith("room_") and room not in _UNVISITED_ROOMS
]


def visit_name(room: str) -> str:
    return "Visit " + LANDMARKS.get(room, room)


EVENT_LOCATIONS: typing.Dict[str, str] = {}
for i, (room, label) in enumerate(SAVE_POINTS.items(), start=1):
    advancement_table[f"Save Point - {label}"] = AdvData(81000 + i, room)
    EVENT_LOCATIONS[f"Save {room}"] = f"Save Point - {label}"
for i, (boss, room) in enumerate(MINI_BOSSES.items(), start=1):
    advancement_table[f"{boss} Encounter"] = AdvData(81100 + i, room)
    EVENT_LOCATIONS[f"Boss {boss}"] = f"{boss} Encounter"
for i, (monster, area) in enumerate(MONSTERS.items(), start=1):
    advancement_table[f"Meet {monster}"] = AdvData(81200 + i, f"{area} Grind Rooms")
    EVENT_LOCATIONS[f"Monster {monster}"] = f"Meet {monster}"
for i, room in enumerate(VISIT_ROOMS, start=1):
    advancement_table[visit_name(room)] = AdvData(82000 + i, room)
    EVENT_LOCATIONS[f"Visit {room}"] = visit_name(room)

SAVE_POINT_LOCATIONS = {f"Save Point - {label}" for label in SAVE_POINTS.values()}
MINI_BOSS_LOCATIONS = {f"{boss} Encounter" for boss in MINI_BOSSES}
MONSTER_LOCATIONS = {f"Meet {monster}" for monster in MONSTERS}
VISIT_LOCATIONS = {visit_name(room) for room in VISIT_ROOMS}
LANDMARK_LOCATIONS = {visit_name(room) for room in LANDMARKS}


def optional_check_enabled(name: str, options) -> bool:
    """Whether the options add this location. True for locations no toggle here controls."""
    if name in SAVE_POINT_LOCATIONS:
        return bool(options.save_point_checks)
    if name in MINI_BOSS_LOCATIONS:
        return bool(options.mini_boss_checks)
    if name in MONSTER_LOCATIONS:
        return bool(options.monster_checks)
    if name in VISIT_LOCATIONS:
        level = options.exploration_checks.value
        return level == 2 or (level == 1 and name in LANDMARK_LOCATIONS)
    return True


exclusion_table = {
    "pacifist": {
        "LOVE 2",
        "LOVE 3",
        "LOVE 4",
        "LOVE 5",
        "LOVE 6",
        "LOVE 7",
        "LOVE 8",
        "LOVE 9",
        "LOVE 10",
        "LOVE 11",
        "LOVE 12",
        "LOVE 13",
        "LOVE 14",
        "LOVE 15",
        "LOVE 16",
        "LOVE 17",
        "LOVE 18",
        "LOVE 19",
        "LOVE 20",
        "ATK 2",
        "ATK 3",
        "ATK 4",
        "ATK 5",
        "ATK 6",
        "ATK 7",
        "ATK 8",
        "ATK 9",
        "ATK 10",
        "ATK 11",
        "ATK 12",
        "ATK 13",
        "ATK 14",
        "ATK 15",
        "ATK 16",
        "ATK 17",
        "ATK 18",
        "ATK 19",
        "ATK 20",
        "DEF 5",
        "DEF 9",
        "DEF 13",
        "DEF 17",
        "DEF 20",
        "HP 2",
        "HP 3",
        "HP 4",
        "HP 5",
        "HP 6",
        "HP 7",
        "HP 8",
        "HP 9",
        "HP 10",
        "HP 11",
        "HP 12",
        "HP 13",
        "HP 14",
        "HP 15",
        "HP 16",
        "HP 17",
        "HP 18",
        "HP 19",
        "HP 20",
        "Snowman Piece 2",
        "Snowman Piece 3",
    },
    "neutral": {
        "Undyne Letter",
        "Sans Hot Dog Sale 1",
        "Sans Hot Cat Sale",
        "Sans Hot Dog Sale 2",
        "Sans Hot Dog Sale 3",
        "Sans Hot Dog Sale 4",
        "Popato Chisps Machine",
        "Hotel Door Hush Puppy",
        "LOVE 2",
        "LOVE 3",
        "LOVE 4",
        "LOVE 5",
        "LOVE 6",
        "LOVE 7",
        "LOVE 8",
        "LOVE 9",
        "LOVE 10",
        "LOVE 11",
        "LOVE 12",
        "LOVE 13",
        "LOVE 14",
        "LOVE 15",
        "LOVE 16",
        "LOVE 17",
        "LOVE 18",
        "LOVE 19",
        "LOVE 20",
        "Papyrus Hangout",
        "Undyne Cook-off",
        "Alphys Date",
        "ATK 2",
        "ATK 3",
        "ATK 4",
        "ATK 5",
        "ATK 6",
        "ATK 7",
        "ATK 8",
        "ATK 9",
        "ATK 10",
        "ATK 11",
        "ATK 12",
        "ATK 13",
        "ATK 14",
        "ATK 15",
        "ATK 16",
        "ATK 17",
        "ATK 18",
        "ATK 19",
        "ATK 20",
        "DEF 5",
        "DEF 9",
        "DEF 13",
        "DEF 17",
        "DEF 20",
        "HP 2",
        "HP 3",
        "HP 4",
        "HP 5",
        "HP 6",
        "HP 7",
        "HP 8",
        "HP 9",
        "HP 10",
        "HP 11",
        "HP 12",
        "HP 13",
        "HP 14",
        "HP 15",
        "HP 16",
        "HP 17",
        "HP 18",
        "HP 19",
        "HP 20",
        "Snowman Piece 2",
        "Snowman Piece 3",
    },
    "genocide": {
        "Undyne Letter",
        "Sans Hot Dog Sale 1",
        "Sans Hot Cat Sale",
        "Sans Hot Dog Sale 2",
        "Sans Hot Dog Sale 3",
        "Sans Hot Dog Sale 4",
        "Popato Chisps Machine",
        "Nicecream Snowdin",
        "Nicecream Waterfall",
        "Free Nicecream",
        "Punch Card",
        "Stained Apron",
        "Hotel Door Hush Puppy",
        "Papyrus Hangout",
        "Undyne Cook-off",
        "Alphys Date",
    },
    "NoLove": {
        "LOVE 2",
        "LOVE 3",
        "LOVE 4",
        "LOVE 5",
        "LOVE 6",
        "LOVE 7",
        "LOVE 8",
        "LOVE 9",
        "LOVE 10",
        "LOVE 11",
        "LOVE 12",
        "LOVE 13",
        "LOVE 14",
        "LOVE 15",
        "LOVE 16",
        "LOVE 17",
        "LOVE 18",
        "LOVE 19",
        "LOVE 20",
    },
    "NoKills": {
    },
    "NoStats": {
        "ATK 2",
        "ATK 3",
        "ATK 4",
        "ATK 5",
        "ATK 6",
        "ATK 7",
        "ATK 8",
        "ATK 9",
        "ATK 10",
        "ATK 11",
        "ATK 12",
        "ATK 13",
        "ATK 14",
        "ATK 15",
        "ATK 16",
        "ATK 17",
        "ATK 18",
        "ATK 19",
        "ATK 20",
        "DEF 5",
        "DEF 9",
        "DEF 13",
        "DEF 17",
        "DEF 20",
        "HP 2",
        "HP 3",
        "HP 4",
        "HP 5",
        "HP 6",
        "HP 7",
        "HP 8",
        "HP 9",
        "HP 10",
        "HP 11",
        "HP 12",
        "HP 13",
        "HP 14",
        "HP 15",
        "HP 16",
        "HP 17",
        "HP 18",
        "HP 19",
        "HP 20",
    },
    "all_routes": {
    },
    "ChestLocations": {
        "Ruins Colored Lever Fall Room",
        "Ruins Toriel's Room",
        "Ruins Toriel's Kitchen",
        "Snowdin Forest Fishing Rod",
        "Snowdin Forest Dog Smell Rating Station",
        "Snowdin Forest Sliding Puzzle Fall Room",
        "Snowdin Town Inn",
        "Snowdin Town Grillby's",
        "Snowdin Town Librarby",
        "Waterfall Piano Puzzle",
        "Waterfall Napstablook's House",
        "Hotland Upper Lab Room",
        "Hotland Resort Restaurant",
        "Snowdin Forest Mysterious Door",
        "Core Alphys 'Other Way' Encounter Room",
        "Core Room Right Of Elevator",
        "Ruins Invisible Crack Maze",
        "New Home Asgore's Room",
    }
}
no_spare = set()
no_kill = set()
for i in range(100):
    no_spare.add("Ruins Spare " + str(i + 1))
    no_spare.add("Snowdin Spare " + str(i + 1))
    no_spare.add("Waterfall Spare " + str(i + 1))
    no_spare.add("Hotland Spare " + str(i + 1))
    no_kill.add("Ruins Kill " + str(i + 1))
    no_kill.add("Snowdin Kill " + str(i + 1))
    no_kill.add("Waterfall Kill " + str(i + 1))
    no_kill.add("Hotland Kill " + str(i + 1))
exclusion_table.__setitem__("NoSpare", no_spare.copy())
exclusion_table.__setitem__("NoKills", no_kill.copy())

events_table = {
}

for _route, _rooms in (("neutral", neutral_missing_rooms), ("genocide", genocide_missing_rooms)):
    exclusion_table[_route] |= {
        name for name in SAVE_POINT_LOCATIONS | VISIT_LOCATIONS if advancement_table[name].er_region in _rooms
    }

# Monsters stop appearing once a Genocide run clears their area.
exclusion_table["genocide"] |= MONSTER_LOCATIONS

_AREA_NAMES = {
    "hub": "Hub", "ruins": "Ruins", "snowdin": "Snowdin", "waterfall": "Waterfall",
    "hotland": "Hotland", "core": "CORE", "new_home": "New Home",
}
location_groups: typing.Dict[str, typing.Set[str]] = {
    "Save Points": SAVE_POINT_LOCATIONS,
    "Mini-Bosses": MINI_BOSS_LOCATIONS,
    "Monsters": MONSTER_LOCATIONS,
    "Landmarks": LANDMARK_LOCATIONS,
    "Room Visits": VISIT_LOCATIONS,
    "Hub Shop": {name for name in advancement_table if name.startswith("Hub Shop ")},
    "Door Approaches": {name for name in advancement_table if name.startswith("Approach Door ")},
    "Bonus Chests": set(exclusion_table["ChestLocations"]),
    "Spares": {name for name in advancement_table if name.split(" ")[1:2] == ["Spare"]},
    "Kills": {name for name in advancement_table if name.split(" ")[1:2] == ["Kill"]},
}
for _name, _data in advancement_table.items():
    if _name.startswith("Approach Door "):
        _area = classify_room_area(_name.removeprefix("Approach Door ").split(" <-> ")[0])
    else:
        _area = classify_room_area(_data.er_region, _name)
    if _area in _AREA_NAMES:
        location_groups.setdefault(_AREA_NAMES[_area], set()).add(_name)
