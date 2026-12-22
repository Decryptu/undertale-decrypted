"""Option groups and presets for Archipelago's option pages. The site's YAML generator exports the same ones."""
from typing import Any, Dict, List

from Options import DeathLink, OptionGroup
from .Options import (
    ATKReductionTraps, AddDoorLocks, AdvancedLogic, AsgoreReqAtk, AsgoreReqDef, BalanceProceduralSpells,
    BonusLocations, BoonPercentage, BoonTypes, ChaosTrapTypes, ChaosTraps, CutItems, DEFReductionTraps,
    DeathLinkAmnesty, EncounterRate, EnemyDamage, EnemyHealth, EntranceRando, ExcludedDoorLocks, ExplorationChecks,
    ExtraKeyPieces, FasterStory, Gifting, GoldRate, GuaranteedFiller, HotlandKillCount, HubShopCost, HubShopMinimum,
    IceTraps, IncludeTemy, KeyHunt, KeyPieces, KillSanity, KillSanityPackSize, LoveReductionTraps,
    MandatoryDoorLocks, MaxHPReductionTraps, MiniBossChecks, MonsterChecks, MonsterRandomization, MusicShuffle,
    NoEquips, OnlyFlakes, ProceduralSpells, ProgressiveArmor, ProgressiveWeapons, RandoBattleOptions,
    RandomizeDogResidue, RandomizeFightButton, RandomizeJump, RandomizeLove, RandomizeShield, RandomizeShoot,
    RandomizeStats, RandomizeStrings, RouteRequired, RuinsKillCount, SansReqHp, SansReqInvTier, SavePointChecks,
    SnowdinKillCount, SpareSanity, SpareSanityMaxSpares, SpareSanityPackSize, SpellsEnabled, StartingArea,
    StartingFun, StartingGold, TrapLink, UndyingReqAtk, UndyingReqDef, UndyingReqHp, WalkingSpeed,
    WaterfallKillCount,
)

option_groups: List[OptionGroup] = [
    OptionGroup("Goal", [
        RouteRequired, StartingArea, AdvancedLogic, KeyHunt, KeyPieces, ExtraKeyPieces,
    ]),
    OptionGroup("Locations and doors", [
        BonusLocations, SavePointChecks, MiniBossChecks, MonsterChecks, ExplorationChecks, RandomizeDogResidue,
        HubShopCost, HubShopMinimum, GuaranteedFiller, EntranceRando, AddDoorLocks, MandatoryDoorLocks,
        ExcludedDoorLocks,
    ]),
    OptionGroup("SOUL abilities", [
        RandomizeJump, RandomizeShoot, RandomizeStrings, RandomizeShield, RandoBattleOptions, RandomizeFightButton,
    ]),
    OptionGroup("Spells", [
        SpellsEnabled, ProceduralSpells, BalanceProceduralSpells,
    ], start_collapsed=True),
    OptionGroup("Gameplay", [
        MonsterRandomization, MusicShuffle, EncounterRate, GoldRate, EnemyDamage, EnemyHealth, WalkingSpeed,
        FasterStory, StartingGold, StartingFun,
    ]),
    OptionGroup("Spare Sanity", [
        SpareSanity, SpareSanityMaxSpares, SpareSanityPackSize,
    ], start_collapsed=True),
    OptionGroup("Genocide: kills and stats", [
        KillSanity, KillSanityPackSize, RuinsKillCount, SnowdinKillCount, WaterfallKillCount, HotlandKillCount,
        RandomizeLove, RandomizeStats, SansReqHp, SansReqInvTier, UndyingReqHp, UndyingReqAtk, UndyingReqDef,
    ], start_collapsed=True),
    OptionGroup("Neutral: Asgore", [
        AsgoreReqAtk, AsgoreReqDef,
    ], start_collapsed=True),
    OptionGroup("Item pool", [
        ProgressiveWeapons, ProgressiveArmor, IncludeTemy, CutItems, NoEquips, OnlyFlakes, BoonPercentage,
        BoonTypes,
    ], start_collapsed=True),
    OptionGroup("Traps", [
        TrapLink, IceTraps, ChaosTraps, ChaosTrapTypes, LoveReductionTraps, MaxHPReductionTraps, ATKReductionTraps,
        DEFReductionTraps,
    ], start_collapsed=True),
    OptionGroup("Archipelago", [
        DeathLink, DeathLinkAmnesty, Gifting,
    ], start_collapsed=True),
]

options_presets: Dict[str, Dict[str, Any]] = {
    "True Pacifist": {
        "route_required": "pacifist",
        "rando_jump": True,
        "rando_strings": True,
        "rando_shield": True,
        "rando_shoot": True,
    },
    "Genocide": {
        "route_required": "genocide",
        "kill_sanity": "locked",
        "rando_love": True,
        "rando_stats": True,
        "prog_weapons": True,
        "prog_armor": True,
    },
    "Spare Sanity": {
        "spare_sanity": "locked",
        "spare_sanity_max": 10,
        "spare_sanity_pack_size": 2,
        "rando_item_button": True,
    },
    "Locked doors": {
        "starting_area": "none",
        "key_hunt": True,
        "key_pieces": 5,
        "extra_key_pieces": 2,
        "door_locks": 30,
    },
    "Explorer": {
        "save_point_checks": True,
        "mini_boss_checks": True,
        "monster_checks": True,
        "exploration_checks": "landmarks",
        "boon_percentage": 25,
        "music_shuffle": True,
        "monster_randomization": True,
        "chaos_traps": 6,
    },
    "All routes": {
        "route_required": "all_routes",
        "rando_jump": True,
        "rando_strings": True,
        "rando_shield": True,
        "prog_weapons": True,
        "prog_armor": True,
    },
}
