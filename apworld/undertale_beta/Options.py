# Ported from jonloveslegos/Archipelago, worlds/undertale_beta/Options.py
# at d761399d82480452e3c1c5a420079eef1e18d065 (release undertale-beta-2.0.0-3.2-fix), MIT License.
from Options import Choice, Toggle, Range, PerGameCommonOptions, OptionSet, NamedRange, StartInventoryPool, DeathLink
from dataclasses import dataclass
from .er_data import door_name_list


class RouteRequired(Choice):
    """Main route of the game required to win."""
    display_name = "Required Route"
    option_neutral = 0
    option_pacifist = 1
    option_genocide = 2
    option_all_routes = 3
    default = 0


class RandomizeJump(Toggle):
    """Adds the ability to jump with the blue soul to the item pool."""
    display_name = "Randomize Blue Soul jump"
    default = 0


class RandomizeShoot(Toggle):
    """Adds the ability to shoot with the yellow soul to the item pool. 
    Is forced off if your only goal is Genocide route, because the ability has no use in that route."""
    display_name = "Randomize Yellow Soul shoot"
    default = 0


class RandomizeStrings(Toggle):
    """Adds the ability to swap strings with the purple soul to the item pool."""
    display_name = "Randomize Purple Soul strings"
    default = 0


class RandomizeShield(Toggle):
    """Adds the ability to block projectiles with the green soul to the item pool."""
    display_name = "Randomize Green Soul shield"
    default = 0


class StartingArea(Choice):
    """Which area to start with access to. (You will always have access to New Home.)"""
    display_name = "Starting Area"
    option_ruins = 0
    option_snowdin = 1
    option_waterfall = 2
    option_hotland = 3
    option_all = 4
    option_none = 5
    default = 0


class BonusLocations(Toggle):
    """Choose to have extra locations as chests at various dead ends across the game."""
    display_name = "Extra locations"
    default = 1


class IncludeTemy(Toggle):
    """Adds Temmy Armor to the item pool."""
    display_name = "Include Temy Armor"
    default = 1


class KeyPieces(Range):
    """How many required Key Pieces are added to the pool, only matters with Key Piece Hunt enabled."""
    display_name = "Key Piece Amount"
    default = 5
    range_start = 1
    range_end = 10


class ExtraKeyPieces(Range):
    """How many extra Key Pieces are added to the pool, only matters with Key Piece Hunt enabled."""
    display_name = "Extra Key Piece Amount"
    default = 0
    range_start = 0
    range_end = 10


class GuaranteedFiller(Range):
    """Guarantee this amount of filler items."""
    display_name = "Guaranteed Filler Amount"
    default = 5
    range_start = 0
    range_end = 20


class HubShopCost(Range):
    """How much each location in the Hub shop costs.
    The Hub shop will be given locations only if there are too little locations elsewhere to put everything."""
    display_name = "Hub Shop Cost"
    default = 50
    range_start = 0
    range_end = 1000


class HubShopMinimum(Range):
    """Keep at least this many Hub Shop locations, even when the item pool fits elsewhere."""
    display_name = "Minimum Hub Shop Checks"
    range_start = 0
    range_end = 20
    default = 0


class KeyHunt(Toggle):
    """Adds Key Pieces to the item pool, you need a specified amount of them to enter the last corridor."""
    display_name = "Key Piece Hunt"
    default = 0


class ProgressiveArmor(Toggle):
    """Makes the armor progressive."""
    display_name = "Progressive Armor"
    default = 0


class ProgressiveWeapons(Toggle):
    """Makes the weapons progressive."""
    display_name = "Progressive Weapons"
    default = 0


class OnlyFlakes(Toggle):
    """Replaces all non-required items, except equipment, with Temmie Flakes."""
    display_name = "Only Temmie Flakes"
    default = 0


class NoEquips(Toggle):
    """Removes all equippable items."""
    display_name = "No Equippables"
    default = 0


class RandomizeLove(Toggle):
    """Makes each LOVE increase a separate item and location. Only matters if your goal includes Genocide route"""
    display_name = "Randomize LOVE"
    default = 0


class RandomizeStats(Toggle):
    """Makes each stat increase from EXP a separate item and location. Only matters if your goal includes Genocide route
    Warning: This tends to spam chat with sending out checks."""
    display_name = "Randomize Stats"
    default = 0


class RandoBattleOptions(Toggle):
    """Turns the ITEM button in battle into an item you have to receive."""
    display_name = "Randomize Item Button"
    default = 0


class KillSanity(Choice):
    """Only matters if your goal includes Genocide route. Randomizes Kills, and optionally locks encounters behind receiving Population Packs
    Off: Fully disabled
    Unlocked: Makes every random encounter kill a location
    Locked: Makes every random encounter kill a location, and requires you to receive Population Packs for the area to be able to encounter enemies"""
    display_name = "Kill Sanity"
    option_off = 0
    option_unlocked = 1
    option_locked = 2
    default = 0


class SpareSanity(Choice):
    """Makes every spare from a random encounter a check, up to how many spare items you have for that area. Only matters if your goal includes the Pacifist or Neutral route
    Off: Fully disabled
    Unlocked: Makes every random encounter spare a location
    Locked: Makes every random encounter spare a location, and requires you to receive Population Packs for the area to send them.
    You can still encounter enemies and spare them regardless of being locked or not, but it wont send out the locations until they are unlocked."""
    display_name = "Spare Sanity"
    option_off = 0
    option_unlocked = 1
    option_locked = 2
    default = 0


class KillSanityPackSize(Range):
    """How many encounters do you unlock per item in Kill Sanity. Only matters if your goal includes Genocide route, and has Kill Sanity on Locked
    Rounds down when you get a pack with more encounters than there are left to unlock in the area"""
    display_name = "Kill Sanity Pack Size"
    default = 5
    range_start = 1
    range_end = 40


class LoveReductionTraps(Range):
    """Adds this many Love Reduction Traps to the pool. Only matters if your goal includes Genocide route, and has Randomize LOVE enabled
    Permenantly reduces your current LOVE by 1 (Max HP and ATK cannot be lowered below 1, and the Stat Menu displays ATK and DEF as 10 lower than it actually is)
    Warning: High values tend to cause many Hub Shop locations to be added to fit all of the items"""
    display_name = "LOVE Reduction Traps"
    default = 0
    range_start = 0
    range_end = 56


class MaxHPReductionTraps(Range):
    """Adds this many Max HP Reduction Traps to the pool. Only matters if your goal includes Genocide route, and has Randomize Stats enabled
    Permenantly reduces your current Max HP by 4 (Minimum of 1)
    Warning: High values tend to cause many Hub Shop locations to be added to fit all of the items"""
    display_name = "Max HP Reduction Traps"
    default = 0
    range_start = 0
    range_end = 24


class ATKReductionTraps(Range):
    """Adds this many ATK Reduction Traps to the pool. Only matters if your goal includes Genocide route, and has Randomize Stats enabled
    Permenantly reduces your current ATK by 2 (Minimum of 1, and is display as 10 lower in the Stat Menu)
    Warning: High values tend to cause many Hub Shop locations to be added to fit all of the items"""
    display_name = "ATK Reduction Traps"
    default = 0
    range_start = 0
    range_end = 24


class DEFReductionTraps(Range):
    """Adds this many DEF Reduction Traps to the pool. Only matters if your goal includes Genocide route, and has Randomize Stats enabled
    Permenantly reduces your current DEF by 1 (No minimum, and is display as 10 lower in the Stat Menu)
    Warning: High values tend to cause many Hub Shop locations to be added to fit all of the items"""
    display_name = "DEF Reduction Traps"
    default = 0
    range_start = 0
    range_end = 15


class CutItems(Toggle):
    """Adds a chance of having cut items in the pool. (Rock Candy, Puppydough Icecream, etc)"""
    display_name = "Cut Items"
    default = 0


class IceTraps(Range):
    """Adds this many Ice Traps to the pool"""
    display_name = "Ice Trap Count"
    default = 0
    range_start = 0
    range_end = 10


class SpareSanityMaxSpares(Range):
    """How many spares you want to be checks in each area. Only matters if your goal includes the Pacifist or Neutral route, and has Spare Sanity enabled
    Warning: It is not recommended to set this to above 25, because there will be this many, times 4, locations that
    will be tedious to obtain. At maximum, that is 400 locations
    that are just for sparing."""
    display_name = "Spare Sanity Max Spares"
    default = 10
    range_start = 1
    range_end = 100


class SpareSanityPackSize(Range):
    """How many spare checks you want to unlock per item. Only matters if your goal includes the Pacifist or Neutral route, and has Spare Sanity on Locked
    Rounds down when you get a pack with more spares than there are left to unlock in the area"""
    display_name = "Spare Sanity Pack Size"
    default = 2
    range_start = 1
    range_end = 100


class SansReqHp(Range):
    """How much Max HP is required prior to fighting Sans. Only matters if your goal includes the Genocide route.
    Vanilla has you at 92 Max HP."""
    display_name = "Sans Required HP"
    default = 80
    range_start = 20
    range_end = 99


class SansReqInvTier(Range):
    """What tier of INV is required prior to fighting Sans. Only matters if your goal includes the Genocide route.
    Tier 0 makes you take damage and karma like normal.
    Tier 1 makes you not take damage once every 5 frames, and karma will have a 1/2 chance to take longer to go down.
    Tier 2 makes you not take damage once every 4 frames, and karma will have a 2/3 chance to take longer to go down.
    Tier 3 makes you not take damage once every 3 frames, and karma will always take longer to go down."""
    display_name = "Sans Required INV Tier"
    default = 1
    range_start = 0
    range_end = 3


class UndyingReqHp(Range):
    """How much Max HP is required prior to fighting Undyne the Undying. Only matters if your goal includes the Genocide route.
    Vanilla has you at around 56 Max HP."""
    display_name = "Undying Required HP"
    default = 40
    range_start = 20
    range_end = 99


class UndyingReqAtk(Range):
    """How much ATK is required prior to fighting Undyne the Undying, including equipment. Only matters if your goal includes the Genocide route.
    Vanilla has you at around 35 ATK."""
    display_name = "Undying Required ATK"
    default = 25
    range_start = 10
    range_end = 208


class UndyingReqDef(Range):
    """How much DEF is required prior to fighting Undyne the Undying, including equipment. Only matters if your goal includes the Genocide route.
    Vanilla has you at around 22 DEF."""
    display_name = "Undying Required DEF"
    default = 16
    range_start = 10
    range_end = 198


class AsgoreReqAtk(Range):
    """How much ATK is required prior to fighting Asgore, only counting equipment. Only matters if your goal includes the Neutral route.
    Vanilla has you at around 15 ATK."""
    display_name = "Asgore Required ATK"
    default = 10
    range_start = 0
    range_end = 25


class AsgoreReqDef(Range):
    """How much DEF is required prior to fighting Asgore, only counting equipment. Only matters if your goal includes the Neutral route.
    Vanilla has you at around 15 DEF."""
    display_name = "Asgore Required DEF"
    default = 10
    range_start = 0
    range_end = 20


class EntranceRando(Toggle):
    """Randomize the connections between rooms (coupled two-way transitions).
    Hub doors stay unchanged, and pressing W in any room warps you back to the hub to prevent softlocks.
    Forces Door Locks off while enabled."""
    display_name = "Entrance Rando"
    default = 0


class Gifting(Toggle):
    """Allows gifting consumable items to other players in the multiworld from the Cell menu in the hub, and receiving gifts in your Infinite Box."""
    display_name = "Gifting"
    default = 0


class SpellsEnabled(OptionSet):
    """Adds the selected Spell types to the pool.
    You will need to equip spells to use them, also adds the TP, Grazing, and Defending systems from Deltarune once a spell is equipped.
    Spells can be cast in the ACT menu once you have a spell equipped, you will also be able to Defend in the SPARE menu for extra TP.

    Valid keys: 
    attack: Spells that deal direct damage to the opponent. (2 total)
    pacifist: Spells that are only useful for sparing the opponent. (1 total)
    violent: Spells that are only useful for damaging the opponent, but do not do so directly. (1 total)
    heal: Spells that heal the player. (3 total)
    gimmick: Spells that don't easily fit into any category, and are usually very different from other spells. (1 total)"""
    display_name = "Spell List"
    default = ["attack", "pacifist", "violent", "heal", "gimmick"]
    valid_keys = frozenset(["attack", "pacifist", "violent", "heal", "gimmick"])


class AddDoorLocks(NamedRange):
    """Amount of random transitions to add locks to that require an item to open.
    The doors at the hub will never be locked
    Adds one location at each locked transition as well, approach the transition to obtain the location, can still be obtained even after unlocking it.
    If the current room has a locked transition, you can press W to warp to the hub, to prevent you from being softlocked inside a one-way room.
    Neutral route goal lowers the possible maximum to 213.
    Genocide route goal lowers the possible maximum to 201."""
    
    display_name = "Door Locks Added"
    default = 0
    range_start = 0
    range_end = 217
    special_range_names = {
        "maximum": range_end,
    }


class RuinsKillCount(NamedRange):
    """Amount of kills needed to clear Ruins.
    Only matters if goal includes Genocide."""
    
    display_name = "Ruins Kill Count"
    default = 20
    range_start = 1
    range_end = 100
    special_range_names = {
        "vanilla": 20,
    }


class SnowdinKillCount(NamedRange):
    """Amount of kills needed to clear Snowdin.
    Only matters if goal includes Genocide."""
    
    display_name = "Snowdin Kill Count"
    default = 16
    range_start = 1
    range_end = 100
    special_range_names = {
        "vanilla": 16,
    }


class WaterfallKillCount(NamedRange):
    """Amount of kills needed to clear Waterfall.
    Only matters if goal includes Genocide."""
    
    display_name = "Waterfall Kill Count"
    default = 18
    range_start = 1
    range_end = 100
    special_range_names = {
        "vanilla": 18,
    }


class HotlandKillCount(NamedRange):
    """Amount of kills needed to clear Hotland.
    Only matters if goal includes Genocide."""
    
    display_name = "Hotland Kill Count"
    default = 40
    range_start = 1
    range_end = 100
    special_range_names = {
        "vanilla": 40,
    }


class MandatoryDoorLocks(OptionSet):
    """Requires the chosen Door Locks to exist, these are in addition to the Door Lock amount"""
    display_name = "Mandatory Door Locks"
    default = []
    valid_keys = frozenset(door_name_list.copy())


class ExcludedDoorLocks(OptionSet):
    """Prevents the chosen Door Locks from existing"""
    display_name = "Excluded Door Locks"
    default = []
    valid_keys = frozenset(door_name_list.copy())


class AdvancedLogic(Toggle):
    """When enabled, logic may require lesser-known knowledge."""
    display_name = "Advanced Logic"
    default = 0


class ProceduralSpells(Range):
    """EARLY FEATURE, MAY BE UNSTABLE OR CONFUSING: Adds this many procedurally-generated spells to the pool that have randomized effects."""
    display_name = "Procedural Spell Amount"
    default = 0
    range_start = 0
    range_end = 20


class BalanceProceduralSpells(Toggle):
    """Make procedural spells cost at least 10% TP and prevent duplicate or harmful effects."""
    display_name = "Balanced Procedural Spells"
    default = 0


class MonsterRandomization(Toggle):
    """Shuffle regular encounter groups within their area using the seed.
    Keeps scripted fights, rare encounters and the number of monsters per encounter intact.
    """
    display_name = "Monster Randomization"


class RandomizeFightButton(Toggle):
    """Adds a FIGHT unlock for regular encounters in Neutral or Pacifist seeds.
    Scripted fights and route-critical encounters always allow FIGHT.
    """
    display_name = "Randomize FIGHT Button"


class FasterStory(Toggle):
    """Shorten selected waits in Alphys scenes, Mettaton segments, the tile puzzle and the CORE laser sequence."""
    display_name = "Faster Story Scenes"


class StartingGold(Range):
    """Gold granted when starting a new game. Does not apply when loading a save."""
    display_name = "Starting Gold"
    range_start = 0
    range_end = 9999
    default = 0


class StartingFun(NamedRange):
    """Choose the initial FUN value, or leave it at the game's random default."""
    display_name = "Starting FUN"
    range_start = 1
    range_end = 100
    special_range_names = {"vanilla": 0}
    default = 0


class TrapLink(Toggle):
    """Share newly received traps with other TrapLink players and receive theirs.
    A linked trap becomes the matching Chaos Trap when that type is in your pool, and an Ice Trap otherwise."""
    display_name = "TrapLink"


class SavePointChecks(Toggle):
    """Makes the first use of each SAVE point a location, up to 27 in total."""
    display_name = "SAVE Point Checks"


class MiniBossChecks(Toggle):
    """Makes finishing a mini-boss encounter a location, by fighting, sparing or fleeing.
    Covers Napstablook, Doggo, Dogamy and Dogaressa, Greater Dog, Shyren, Mad Dummy, the Royal Guards and Muffet."""
    display_name = "Mini-Boss Checks"


class ExplorationChecks(Choice):
    """Makes entering rooms for the first time a location.
    Off: Fully disabled
    Landmarks: About 35 notable places, such as Grillby's, the Snail Farm or the Art Club Room
    All Rooms: Every room you can reach, over 200 locations. Most of the added items are filler."""
    display_name = "Exploration Checks"
    option_off = 0
    option_landmarks = 1
    option_all_rooms = 2
    default = 0


class MonsterChecks(Toggle):
    """Makes meeting each kind of regular monster for the first time a location, up to 23 in total.
    Only monsters you can keep running into count: Gyftrot needs Monster Randomization, which can also leave out Tsunderplane or Pyrope.
    Has no effect if your only goal is Genocide route, because clearing an area removes its monsters."""
    display_name = "Monster Checks"


class MusicShuffle(Toggle):
    """Shuffle area and shop themes among themselves, and battle themes among themselves, using the seed.
    Songs tied to cutscenes keep their place."""
    display_name = "Music Shuffle"


class EncounterRate(NamedRange):
    """How often random encounters happen, as a percentage of the normal rate. Higher values help with Spare Sanity and Kill Sanity."""
    display_name = "Encounter Rate"
    range_start = 25
    range_end = 400
    default = 100
    special_range_names = {
        "half": 50,
        "vanilla": 100,
        "double": 200,
    }


class GoldRate(NamedRange):
    """How much gold regular battles give, as a percentage of the normal amount."""
    display_name = "Battle Gold"
    range_start = 0
    range_end = 1000
    default = 100
    special_range_names = {
        "none": 0,
        "vanilla": 100,
        "double": 200,
    }


class EnemyDamage(NamedRange):
    """How much damage enemies deal, as a percentage of the normal amount. One Hit makes any damage lethal.
    Not counted by logic. Story battles that cannot be lost are unaffected."""
    display_name = "Enemy Damage"
    range_start = 100
    range_end = 1000
    default = 100
    special_range_names = {
        "vanilla": 100,
        "double": 200,
        "one_hit": 1000,
    }


class EnemyHealth(NamedRange):
    """How much HP monsters in random encounters have, as a percentage of the normal amount.
    Bosses and other scripted fights keep their HP. Not counted by logic."""
    display_name = "Enemy HP"
    range_start = 25
    range_end = 400
    default = 100
    special_range_names = {
        "half": 50,
        "vanilla": 100,
        "double": 200,
    }


class WalkingSpeed(NamedRange):
    """How fast you walk, as a percentage of the normal speed.
    Random encounters depend on time spent walking, so you also meet fewer of them on the way."""
    display_name = "Walking Speed"
    range_start = 100
    range_end = 200
    default = 100
    special_range_names = {
        "vanilla": 100,
        "fast": 150,
        "double": 200,
    }


class BoonPercentage(Range):
    """Chance for each randomly chosen filler item to be a boon, a helpful effect that starts when you receive it.
    Has no effect with Only Temmie Flakes."""
    display_name = "Boon Percentage"
    range_start = 0
    range_end = 100
    default = 0


class BoonTypes(OptionSet):
    """Which boons Boon Percentage can add. Timers only run while walking around.

    Valid keys:
    full_heal: Restores all of your HP.
    repel: No random encounters for 60 seconds.
    swift: Walk faster for 60 seconds.
    lucky_gold: Your next 3 battles that pay gold pay double."""
    display_name = "Boon Types"
    default = ["full_heal", "repel", "swift", "lucky_gold"]
    valid_keys = frozenset(["full_heal", "repel", "swift", "lucky_gold"])


class DeathLinkAmnesty(Range):
    """How many of your deaths it takes to send one DeathLink. Only matters with DeathLink enabled.
    You still receive every death from other players."""
    display_name = "DeathLink Amnesty"
    range_start = 1
    range_end = 20
    default = 1


class ChaosTraps(Range):
    """Adds this many traps to the pool, picked at random from Chaos Trap Types."""
    display_name = "Chaos Trap Count"
    range_start = 0
    range_end = 30
    default = 0


class ChaosTrapTypes(OptionSet):
    """Which traps Chaos Trap Count can add. They take effect while walking around.

    Valid keys:
    ambush: The next random encounter starts immediately, once you are in a room that has them.
    low_hp: Drops you to 1 HP.
    gold_thief: Steals a quarter of your gold.
    reverse: Reverses your walking controls for 15 seconds.
    blackout: Darkens everything except a small area around you for 20 seconds.
    annoying_dog: A huge dog walks across the screen for 15 seconds."""
    display_name = "Chaos Trap Types"
    default = ["ambush", "low_hp", "gold_thief", "reverse", "blackout", "annoying_dog"]
    valid_keys = frozenset(["ambush", "low_hp", "gold_thief", "reverse", "blackout", "annoying_dog"])


class RandomizeDogResidue(Toggle):
    """Randomize the Dog Residue from completing the Piano puzzle in Waterfall."""
    display_name = "Randomize Dog Residue"
    default = 0


@dataclass
class UndertaleOptions(PerGameCommonOptions):
    start_inventory_from_pool:                StartInventoryPool
    route_required:                           RouteRequired
    starting_area:                            StartingArea
    bonus_locations:                          BonusLocations
    save_point_checks:                        SavePointChecks
    mini_boss_checks:                         MiniBossChecks
    exploration_checks:                       ExplorationChecks
    monster_checks:                           MonsterChecks
    guaranteed_filler:                        GuaranteedFiller
    hub_shop_cost:                            HubShopCost
    advanced_logic:                           AdvancedLogic
    key_hunt:                                 KeyHunt
    key_pieces:                               KeyPieces
    extra_key_pieces:                         ExtraKeyPieces
    rando_dog_residue:                        RandomizeDogResidue
    rando_item_button:                        RandoBattleOptions
    rando_fight_button:                       RandomizeFightButton
    rando_jump:                               RandomizeJump
    rando_shoot:                              RandomizeShoot
    rando_strings:                            RandomizeStrings
    rando_shield:                             RandomizeShield
    rando_love:                               RandomizeLove
    rando_stats:                              RandomizeStats
    enabled_spells:                           SpellsEnabled
    procedural_spell_amount:                  ProceduralSpells
    balance_procedural_spells:                 BalanceProceduralSpells
    monster_randomization:                    MonsterRandomization
    faster_story:                              FasterStory
    music_shuffle:                             MusicShuffle
    encounter_rate:                            EncounterRate
    gold_rate:                                 GoldRate
    enemy_damage:                              EnemyDamage
    enemy_health:                              EnemyHealth
    walk_speed:                                WalkingSpeed
    starting_gold:                             StartingGold
    starting_fun:                              StartingFun
    trap_link:                                 TrapLink
    hub_shop_minimum:                          HubShopMinimum
    spare_sanity:                             SpareSanity
    spare_sanity_max:                         SpareSanityMaxSpares
    spare_sanity_pack_size:                   SpareSanityPackSize
    kill_sanity:                              KillSanity
    kill_sanity_pack_size:                    KillSanityPackSize
    ruins_kill_count:                         RuinsKillCount
    snowdin_kill_count:                       SnowdinKillCount
    waterfall_kill_count:                     WaterfallKillCount
    hotland_kill_count:                       HotlandKillCount
    door_locks:                               AddDoorLocks
    mandatory_door_locks:                     MandatoryDoorLocks
    excluded_door_locks:                      ExcludedDoorLocks
    sans_req_hp:                              SansReqHp
    sans_req_inv_tier:                        SansReqInvTier
    undying_req_hp:                           UndyingReqHp
    undying_req_atk:                          UndyingReqAtk
    undying_req_def:                          UndyingReqDef
    asgore_req_atk:                           AsgoreReqAtk
    asgore_req_def:                           AsgoreReqDef
    prog_armor:                               ProgressiveArmor
    prog_weapons:                             ProgressiveWeapons
    temy_include:                             IncludeTemy
    cut_items:                                CutItems
    no_equips:                                NoEquips
    only_flakes:                              OnlyFlakes
    ice_traps:                                IceTraps
    chaos_traps:                              ChaosTraps
    chaos_trap_types:                         ChaosTrapTypes
    boon_percentage:                          BoonPercentage
    boon_types:                               BoonTypes
    love_reduction_traps:                     LoveReductionTraps
    max_hp_reduction_traps:                   MaxHPReductionTraps
    atk_reduction_traps:                      ATKReductionTraps
    def_reduction_traps:                      DEFReductionTraps
    gifting:                                  Gifting
    death_link:                               DeathLink
    death_link_amnesty:                       DeathLinkAmnesty
    entrance_rando:                           EntranceRando
