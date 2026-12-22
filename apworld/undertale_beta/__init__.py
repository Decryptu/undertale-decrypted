# Ported from jonloveslegos/Archipelago, worlds/undertale_beta/__init__.py
# at d761399d82480452e3c1c5a420079eef1e18d065 (release undertale-beta-2.0.0-3.2-fix), MIT License.
from .Items import UndertaleItem, item_table, required_armor, required_weapons, non_key_items, key_items, \
    junk_weights_all, junk_weights_neutral, junk_weights_pacifist, junk_weights_genocide, \
    junk_weights_cut_items, boons, chaos_traps, item_groups, spells_attack, spells_heal, spells_gimmicks, spells_pacifist, spells_violent
from .Locations import advancement_table, exclusion_table, location_groups, ENCOUNTER_POOLS
from .er_rules import set_er_location_rules
from .er_scripts import create_er_regions_vanilla, UndertaleERLocation, assemble_er, apply_er_pairings, \
    er_hint_text
from .er_data import door_name_list, genocide_missing_rooms, neutral_missing_rooms
from worlds.generic.Rules import exclusion_rules
from BaseClasses import Tutorial, Item, MultiWorld
from .Options import UndertaleOptions
from .option_groups import option_groups, options_presets
from .Spells import _undertale_procedural_spell, spell_effects, targeting_spell_effects, numerical_spell_effects, soul_spell_effects, unaffected_by_secondary
from worlds.AutoWorld import World, WebWorld
from worlds.LauncherComponents import Component, Type, components, launch as launch_component
from random import Random
from typing import Dict, List, Any
import math
import typing


# Looping themes the game loads by name. Each pool is shuffled on its own.
_MUSIC_POOLS = (
    ("ruins", "snowy", "town", "waterfall", "waterquiet", "temvillage", "lab", "anothermedium", "hotel",
     "core", "house1", "napstahouse", "shop", "temshop", "dogroom", "mysteriousroom2"),
    ("battle1", "battle2", "boss1", "ghostbattle", "papyrusboss", "dummybattle", "undyneboss", "spider",
     "mettatonbattle", "mettaton_ex", "vsasgore", "x_undyne", "mettaton_neo", "zz_megalovania"),
)



def run_client(*args: str) -> None:
    from .UndertaleClient import main  # lazy import
    launch_component(main, name="UndertaleClient", args=args)


components.append(Component(
    "Undertale Beta Client", func=run_client, component_type=Type.CLIENT,
    game_name="Undertale Beta", supports_uri=True,
))


def data_path(file_name: str):
    import pkgutil
    return pkgutil.get_data(__name__, "data/" + file_name)


class UndertaleWeb(WebWorld):
    tutorials = [Tutorial(
        "Multiworld Setup Guide",
        "A guide to setting up the Archipelago Undertale software on your computer. This guide covers "
        "single-player, multiworld, and related software.",
        "English",
        "setup_en.md",
        "setup/en",
        ["Mewlif"]
    )]
    option_groups = option_groups
    options_presets = options_presets


class UndertaleWorld(World):
    """
    Undertale is an RPG where every choice you make matters. You could choose to hurt all the enemies, eventually
    causing genocide of the monster species. Or you can spare all the enemies, befriending them and freeing them
    from their underground prison.
    """
    game = "Undertale Beta"
    options_dataclass = UndertaleOptions
    options: UndertaleOptions
    web = UndertaleWeb()
    topology_present = True
    ut_can_gen_without_yaml = True
    glitches_item_name = "Out of Logic Access"

    item_name_to_id = {name: data.code for name, data in item_table.items()}
    location_name_to_id = {name: data.id for name, data in advancement_table.items()}

    item_name_groups = item_groups
    location_name_groups = location_groups

    data_version = 7
    er_portal_hints: Dict[int, str]

    def interpret_slot_data(self, slot_data: dict[str, Any]) -> dict[str, Any]:
        if "Locked Doors" in slot_data:
            self.all_door_locks = list(slot_data["Locked Doors"])
        return slot_data

    def _apply_slot_data_options(self, slot_data: dict[str, Any]) -> None:
        for name, val in slot_data.items():
            opt = getattr(self.options, name, None)
            if opt is None:
                continue
            if isinstance(val, str) and hasattr(opt, "options") and val in opt.options:
                opt.value = opt.options[val]
            elif isinstance(opt.value, set):
                opt.value = set(val)
            elif isinstance(opt.value, dict):
                opt.value = dict(val)
            elif isinstance(val, bool):
                opt.value = int(val)
            else:
                opt.value = val

    def __init__(self, multiworld: "MultiWorld", player: int):
        super().__init__(multiworld, player)
        self.all_door_locks: List[str] = []
        self.procedural_spells_list: List[_undertale_procedural_spell] = []
        self.hub_shop_count: int = 0
        self.entrance_pairings: List[tuple[str, str]] = []
        self.encounters: Dict[int, int] = {}

    def _get_undertale_data(self):
        return {
            "world_seed": self.random.getrandbits(32),
            "seed_name": self.multiworld.seed_name,
            "player_name": self.multiworld.get_player_name(self.player),
            "player_id": self.player,
            "client_version": self.required_client_version,
            "race": self.multiworld.is_race,
            "route_required": self.options.route_required.current_key,
            "starting_area": self.options.starting_area.current_key,
            "temy_include": bool(self.options.temy_include.value),
            "only_flakes": bool(self.options.only_flakes.value),
            "no_equips": bool(self.options.no_equips.value),
            "key_hunt": bool(self.options.key_hunt.value),
            "key_pieces": self.options.key_pieces.value,
            "extra_key_pieces": self.options.extra_key_pieces.value,
            "rando_love": bool(self.options.rando_love.value),
            "rando_stats": bool(self.options.rando_stats.value),
            "prog_armor": bool(self.options.prog_armor.value),
            "prog_weapons": bool(self.options.prog_weapons.value),
            "rando_item_button": bool(self.options.rando_item_button.value),
            "rando_fight_button": bool(self.options.rando_fight_button.value),
            "kill_sanity": self.options.kill_sanity.current_key,
            "rando_jump": bool(self.options.rando_jump.value),
            "rando_shoot": bool(self.options.rando_shoot.value),
            "rando_strings": bool(self.options.rando_strings.value),
            "rando_shield": bool(self.options.rando_shield.value),
            "cut_items": bool(self.options.cut_items.value),
            "kill_sanity_pack_size": self.options.kill_sanity_pack_size.value,
            "ice_traps": self.options.ice_traps.value,
            "spare_sanity": self.options.spare_sanity.current_key,
            "gifting": bool(self.options.gifting.value),
            "death_link": bool(self.options.death_link.value),
            "entrance_rando": bool(self.options.entrance_rando.value),
            "spare_sanity_max": self.options.spare_sanity_max.value,
            "spare_sanity_pack_size": self.options.spare_sanity_pack_size.value,
            "bonus_locations": bool(self.options.bonus_locations.value),
            "guaranteed_filler": self.options.guaranteed_filler.value,
            "hub_shop_cost": self.options.hub_shop_cost.value,
            "hub_shop_minimum": self.options.hub_shop_minimum.value,
            "enabled_spells": set(self.options.enabled_spells.value),
            "door_locks": self.options.door_locks.value,
            "mandatory_door_locks": set(self.options.mandatory_door_locks.value),
            "excluded_door_locks": set(self.options.excluded_door_locks.value),
            "love_reduction_traps": self.options.love_reduction_traps.value,
            "max_hp_reduction_traps": self.options.max_hp_reduction_traps.value,
            "atk_reduction_traps": self.options.atk_reduction_traps.value,
            "def_reduction_traps": self.options.def_reduction_traps.value,
            "sans_req_hp": self.options.sans_req_hp.value,
            "sans_req_inv_tier": self.options.sans_req_inv_tier.value,
            "undying_req_hp": self.options.undying_req_hp.value,
            "undying_req_atk": self.options.undying_req_atk.value,
            "undying_req_def": self.options.undying_req_def.value,
            "asgore_req_atk": self.options.asgore_req_atk.value,
            "asgore_req_def": self.options.asgore_req_def.value,
            "start_inventory_from_pool": self.options.start_inventory_from_pool.value,
            "advanced_logic": bool(self.options.advanced_logic.value),
            "procedural_spell_amount": self.options.procedural_spell_amount.value,
            "balance_procedural_spells": bool(self.options.balance_procedural_spells.value),
            "monster_randomization": bool(self.options.monster_randomization.value),
            "faster_story": bool(self.options.faster_story.value),
            "save_point_checks": bool(self.options.save_point_checks.value),
            "mini_boss_checks": bool(self.options.mini_boss_checks.value),
            "exploration_checks": self.options.exploration_checks.current_key,
            "monster_checks": bool(self.options.monster_checks.value),
            "music_shuffle": bool(self.options.music_shuffle.value),
            "encounter_rate": self.options.encounter_rate.value,
            "gold_rate": self.options.gold_rate.value,
            "enemy_damage": self.options.enemy_damage.value,
            "enemy_health": self.options.enemy_health.value,
            "walk_speed": self.options.walk_speed.value,
            "boon_percentage": self.options.boon_percentage.value,
            "boon_types": sorted(self.options.boon_types.value),
            "death_link_amnesty": self.options.death_link_amnesty.value,
            "chaos_traps": self.options.chaos_traps.value,
            "chaos_trap_types": sorted(self.options.chaos_trap_types.value),
            "starting_gold": self.options.starting_gold.value,
            "starting_fun": self.options.starting_fun.value,
            "trap_link": bool(self.options.trap_link.value),
            "ruins_kill_count": self.options.ruins_kill_count.value,
            "snowdin_kill_count": self.options.snowdin_kill_count.value,
            "waterfall_kill_count": self.options.waterfall_kill_count.value,
            "hotland_kill_count": self.options.hotland_kill_count.value,
            "rando_dog_residue": bool(self.options.rando_dog_residue.value)
        }

    def _shuffle_encounters(self) -> Dict[int, int]:
        encounter_random = Random(f"{self.multiworld.seed_name}/{self.player}/encounters")
        encounters: Dict[int, int] = {}
        for pool in ENCOUNTER_POOLS:
            shuffled = list(pool)
            encounter_random.shuffle(shuffled)
            if tuple(shuffled) == pool:
                shuffled = shuffled[1:] + shuffled[:1]
            encounters.update(zip(pool, shuffled))
        return encounters

    def get_filler_item_name(self):
        if self.options.boon_percentage.value and self.options.boon_types.value and not self.options.only_flakes \
                and self.random.randrange(100) < self.options.boon_percentage.value:
            return boons[self.random.choice(sorted(self.options.boon_types.value))]
        if self.options.route_required == "all_routes":
            junk_pool = junk_weights_all.copy()
        elif self.options.route_required == "genocide":
            junk_pool = junk_weights_genocide.copy()
        elif self.options.route_required == "neutral":
            junk_pool = junk_weights_neutral.copy()
        elif self.options.route_required == "pacifist":
            junk_pool = junk_weights_pacifist.copy()
        else:
            junk_pool = junk_weights_all.copy()
        if self.options.cut_items:
            junk_pool = junk_pool | junk_weights_cut_items.copy()
        if not self.options.only_flakes:
            return self.random.choices(list(junk_pool.keys()), weights=list(junk_pool.values()))[0]
        else:
            return "Temmie Flakes"

    def generate_early(self):
        re_gen_passthrough = getattr(self.multiworld, "re_gen_passthrough", {})
        ut_slot_data: dict[str, Any] | None = (
            re_gen_passthrough[self.game]
            if re_gen_passthrough and self.game in re_gen_passthrough
            else None
        )
        if ut_slot_data is not None:
            self._apply_slot_data_options(ut_slot_data)
            self.hub_shop_count = int(ut_slot_data.get("hub_shop_count", 0))

        if self.options.route_required.current_key != "genocide" and \
                self.options.route_required.current_key != "all_routes":
            self.options.kill_sanity.value = 0
            self.options.rando_love.value = 0
            self.options.rando_stats.value = 0
        if self.options.route_required.current_key == "genocide":
            self.options.spare_sanity.value = 0
            self.options.rando_shoot.value = 0
        if self.options.route_required.current_key in ("genocide", "all_routes"):
            self.options.rando_fight_button.value = 0
        if self.options.kill_sanity.value != 2:
            self.options.kill_sanity_pack_size.value = 100
        if self.options.spare_sanity.value == 1:
            self.options.spare_sanity_pack_size.value = self.options.spare_sanity_max.value
        if self.options.entrance_rando.value:
            self.options.door_locks.value = 0
            self.options.mandatory_door_locks.value = set()

        self.encounters = {}
        if self.options.monster_randomization:
            self.encounters = dict(ut_slot_data.get("Monster Encounters", ())) if ut_slot_data is not None \
                else self._shuffle_encounters()

        self.procedural_spells_list = []
        if ut_slot_data is None and self.options.procedural_spell_amount.value > 0:
            for _ in range(self.options.procedural_spell_amount.value):
                for _ in range(500):
                    stats_lv1_total = 0
                    stats_lv19_total = 0
                    enemy_def_stats = 0
                    temp_proc_spell = _undertale_procedural_spell()
                    temp_proc_spell.effect_one = self.random.choice(list(spell_effects.keys()))
                    temp_proc_spell.effect_two = self.random.choice(list(spell_effects.keys())+(["none"]*10))
                    if self.options.balance_procedural_spells:
                        if temp_proc_spell.effect_one == "self_defense_reduction":
                            continue
                        if temp_proc_spell.effect_two in (temp_proc_spell.effect_one, "self_defense_reduction"):
                            temp_proc_spell.effect_two = "none"
                    temp_proc_spell.tp_cost = 0
                    if ((temp_proc_spell.effect_one in numerical_spell_effects) or (temp_proc_spell.effect_two in numerical_spell_effects)) and ((temp_proc_spell.effect_one in targeting_spell_effects) or (temp_proc_spell.effect_two in targeting_spell_effects)):
                        temp_returned = self.gen_random_spell_stats([-5, 5],[-5, 5],[-1, 3],[-3, 3])
                        temp_proc_spell.target_def_mult = temp_returned[0]
                        temp_proc_spell.target_def_add = temp_returned[1]
                        temp_proc_spell.target_def_sub = temp_returned[2]
                        temp_proc_spell.target_def_div = temp_returned[3]
                        enemy_def_stats = (temp_proc_spell.target_def_add-temp_proc_spell.target_def_sub)*(temp_proc_spell.target_def_mult/temp_proc_spell.target_def_div)
                    if ((temp_proc_spell.effect_one in numerical_spell_effects) or (temp_proc_spell.effect_two in numerical_spell_effects)):
                        temp_forced_stat = self.random.choice(["atk", "def", "lv", "hp"])
                        temp_returned = self.gen_random_spell_stats([-20, 20],[-20, 20],[-5, 5],[-5, 5])
                        temp_proc_spell.atk_mult = temp_returned[0]
                        if temp_forced_stat == "atk" and temp_proc_spell.atk_mult <= 0:
                            temp_proc_spell.atk_mult = 1
                        if temp_proc_spell.atk_mult > 0:
                            temp_proc_spell.atk_add = temp_returned[1]
                            temp_proc_spell.atk_sub = temp_returned[2]
                            temp_proc_spell.atk_div = temp_returned[3]
                        stats_lv19_total += (temp_proc_spell.atk_add-temp_proc_spell.atk_sub+46)*(temp_proc_spell.atk_mult/temp_proc_spell.atk_div)
                        stats_lv1_total += (temp_proc_spell.atk_add-temp_proc_spell.atk_sub+10)*(temp_proc_spell.atk_mult/temp_proc_spell.atk_div)
                        temp_returned = self.gen_random_spell_stats([-10, 10],[-10, 10],[-5, 5],[-5, 5])
                        temp_proc_spell.def_mult = temp_returned[0]
                        if temp_forced_stat == "def" and temp_proc_spell.def_mult <= 0:
                            temp_proc_spell.def_mult = 1
                        if temp_proc_spell.def_mult > 0:
                            temp_proc_spell.def_add = temp_returned[1]
                            temp_proc_spell.def_sub = temp_returned[2]
                            temp_proc_spell.def_div = temp_returned[3]
                        stats_lv19_total += (temp_proc_spell.def_add-temp_proc_spell.def_sub+14)*(temp_proc_spell.def_mult/temp_proc_spell.def_div)
                        stats_lv1_total += (temp_proc_spell.def_add-temp_proc_spell.def_sub+10)*(temp_proc_spell.def_mult/temp_proc_spell.def_div)
                        temp_returned = self.gen_random_spell_stats([-20, 20],[-20, 20],[-2, 2],[-2, 2])
                        temp_proc_spell.hp_mult = temp_returned[0]
                        if temp_forced_stat == "hp" and temp_proc_spell.hp_mult <= 0:
                            temp_proc_spell.hp_mult = 1
                        if temp_proc_spell.hp_mult > 0:
                            temp_proc_spell.hp_add = temp_returned[1]
                            temp_proc_spell.hp_sub = temp_returned[2]
                            temp_proc_spell.hp_div = temp_returned[3]
                        stats_lv19_total += (temp_proc_spell.hp_add-temp_proc_spell.hp_sub+92)*(temp_proc_spell.hp_mult/temp_proc_spell.hp_div)
                        stats_lv1_total += (temp_proc_spell.hp_add-temp_proc_spell.hp_sub+20)*(temp_proc_spell.hp_mult/temp_proc_spell.hp_div)
                        temp_returned = self.gen_random_spell_stats([-5, 5],[-5, 5],[-2, 2],[-2, 2])
                        temp_proc_spell.lv_mult = temp_returned[0]
                        if temp_forced_stat == "lv" and temp_proc_spell.lv_mult <= 0:
                            temp_proc_spell.lv_mult = 1
                        if temp_proc_spell.lv_mult > 0:
                            temp_proc_spell.lv_add = temp_returned[1]
                            temp_proc_spell.lv_sub = temp_returned[2]
                            temp_proc_spell.lv_div = temp_returned[3]
                        stats_lv19_total += (temp_proc_spell.lv_add-temp_proc_spell.lv_sub+19)*(temp_proc_spell.lv_mult/temp_proc_spell.lv_div)
                        stats_lv1_total += (temp_proc_spell.lv_add-temp_proc_spell.lv_sub+1)*(temp_proc_spell.lv_mult/temp_proc_spell.lv_div)
                        temp_returned = self.gen_random_spell_stats([-10, 10],[-10, 10],[1, 1],[-2, 2])
                        temp_proc_spell.total_mult = max(1, self.random.randint(-1, 2))
                        temp_proc_spell.total_add = temp_returned[1]
                        temp_proc_spell.total_sub = temp_returned[2]
                        temp_proc_spell.total_div = temp_returned[3]
                        stats_lv19_total = max(1, math.floor(temp_proc_spell.total_add-temp_proc_spell.total_sub+(stats_lv19_total))*(temp_proc_spell.total_mult/temp_proc_spell.total_div))
                        stats_lv1_total = max(1, math.floor(temp_proc_spell.total_add-temp_proc_spell.total_sub+(stats_lv1_total))*(temp_proc_spell.total_mult/temp_proc_spell.total_div))
                    if temp_proc_spell.effect_one in soul_spell_effects or temp_proc_spell.effect_two in soul_spell_effects:
                        temp_proc_spell.soul_mode_length = max(1, self.random.randint(-4, 8))

                    if temp_proc_spell.effect_two != "none":
                        if temp_proc_spell.effect_two in targeting_spell_effects:
                            average_spell_mult = ((max(1, math.floor(stats_lv1_total/2)-enemy_def_stats)/spell_effects[temp_proc_spell.effect_two].lv_1_value) + (max(1, math.floor(stats_lv19_total/2)-enemy_def_stats)/spell_effects[temp_proc_spell.effect_two].lv_19_value))/2
                            temp_proc_spell.tp_cost += (spell_effects[temp_proc_spell.effect_two].tension_mod) * average_spell_mult
                        elif temp_proc_spell.effect_two in numerical_spell_effects:
                            average_spell_mult = ((max(1, math.floor(stats_lv1_total/2))/spell_effects[temp_proc_spell.effect_two].lv_1_value) + (max(1, math.floor(stats_lv19_total/2))/spell_effects[temp_proc_spell.effect_two].lv_19_value))/2
                            temp_proc_spell.tp_cost += (spell_effects[temp_proc_spell.effect_two].tension_mod) * average_spell_mult
                        elif temp_proc_spell.effect_two in soul_spell_effects:
                            temp_proc_spell.tp_cost += (spell_effects[temp_proc_spell.effect_two].tension_mod) * ((temp_proc_spell.soul_mode_length/2)/spell_effects[temp_proc_spell.effect_two].lv_1_value)
                        elif temp_proc_spell.effect_two in unaffected_by_secondary:
                            temp_proc_spell.tp_cost += spell_effects[temp_proc_spell.effect_two].tension_mod
                        else:
                            temp_proc_spell.tp_cost += spell_effects[temp_proc_spell.effect_two].tension_mod/2
                    
                    if temp_proc_spell.effect_one != "none":
                        if temp_proc_spell.effect_one in targeting_spell_effects:
                            average_spell_mult = ((max(1, math.floor(stats_lv1_total)-enemy_def_stats)/spell_effects[temp_proc_spell.effect_one].lv_1_value) + (max(1, math.floor(stats_lv19_total)-enemy_def_stats)/spell_effects[temp_proc_spell.effect_one].lv_19_value))/2
                            temp_proc_spell.tp_cost += (spell_effects[temp_proc_spell.effect_one].tension_mod) * average_spell_mult
                        elif temp_proc_spell.effect_one in numerical_spell_effects:
                            average_spell_mult = ((max(1, math.floor(stats_lv1_total))/spell_effects[temp_proc_spell.effect_one].lv_1_value) + (max(1, math.floor(stats_lv19_total))/spell_effects[temp_proc_spell.effect_one].lv_19_value))/2
                            temp_proc_spell.tp_cost += (spell_effects[temp_proc_spell.effect_one].tension_mod) * average_spell_mult
                        elif temp_proc_spell.effect_one in soul_spell_effects:
                            temp_proc_spell.tp_cost += (spell_effects[temp_proc_spell.effect_one].tension_mod) * ((temp_proc_spell.soul_mode_length)/spell_effects[temp_proc_spell.effect_one].lv_1_value)
                        elif temp_proc_spell.effect_one in unaffected_by_secondary:
                            temp_proc_spell.tp_cost += spell_effects[temp_proc_spell.effect_one].tension_mod
                    temp_proc_spell.tp_cost = math.floor(temp_proc_spell.tp_cost)
                    if self.options.balance_procedural_spells:
                        temp_proc_spell.tp_cost = max(25, temp_proc_spell.tp_cost)
                    if -250 <= temp_proc_spell.tp_cost <= 250 and temp_proc_spell not in self.procedural_spells_list:
                        self.procedural_spells_list.append(temp_proc_spell)
                        break
                else:
                    raise ValueError(f"{self.player_name}: could not generate a unique procedural spell")
            
        if ut_slot_data is not None:
            self.all_door_locks = list(ut_slot_data.get("Locked Doors", []))
        else:
            self.all_door_locks = []
            if self.options.door_locks.value > 0:
                rand_door_list = door_name_list.copy()
                if self.options.route_required.current_key == "neutral":
                    rand_door_list = [item for item in rand_door_list if (item.split(" <-> ")[0] not in neutral_missing_rooms and item.split(" <-> ")[1] not in neutral_missing_rooms)]
                if self.options.route_required.current_key == "genocide":
                    rand_door_list = [item for item in rand_door_list if (item.split(" <-> ")[0] not in genocide_missing_rooms and item.split(" <-> ")[1] not in genocide_missing_rooms)]
                rand_door_list = [item for item in rand_door_list if (item not in self.options.excluded_door_locks.value and item not in self.options.mandatory_door_locks.value and item.split(" <-> ")[1]+" <-> "+item.split(" <-> ")[0] not in self.options.mandatory_door_locks.value and item.split(" <-> ")[1]+" <-> "+item.split(" <-> ")[0] not in self.options.excluded_door_locks.value)]
                amount_to_add = min(len(rand_door_list), self.options.door_locks.value)
                self.random.shuffle(rand_door_list)
                for i in range(amount_to_add):
                    self.all_door_locks.append(rand_door_list.pop())
            if len(self.options.mandatory_door_locks.value) > 0:
                # A lock in a room the route never opens could not be approached.
                missing_rooms = {
                    "neutral": neutral_missing_rooms, "genocide": genocide_missing_rooms,
                }.get(self.options.route_required.current_key, ())
                self.all_door_locks.extend(
                    door for door in door_name_list
                    if door in self.options.mandatory_door_locks.value
                    and not any(room in missing_rooms for room in door.split(" <-> "))
                )

    def create_items(self):
        exclusion_pool = set()
        # Generate item pool
        itempool = []
        # Add all required progression items
        for name, num in key_items.items():
            itempool += [name] * num
        for name, num in required_armor.items():
            itempool += [name] * num
        for name, num in required_weapons.items():
            itempool += [name] * num
        for name, num in non_key_items.items():
            itempool += [name] * num
            
        for door in self.all_door_locks:
            itempool += ["Door Unlock - "+door]

        if "attack" in self.options.enabled_spells:
            for name, num in spells_attack.items():
                itempool += [name] * num
        if "heal" in self.options.enabled_spells:
            for name, num in spells_heal.items():
                itempool += [name] * num
        if "pacifist" in self.options.enabled_spells:
            for name, num in spells_pacifist.items():
                itempool += [name] * num
        if "violent" in self.options.enabled_spells:
            for name, num in spells_violent.items():
                itempool += [name] * num
        if "gimmick" in self.options.enabled_spells:
            for name, num in spells_gimmicks.items():
                itempool += [name] * num
        if self.options.rando_item_button:
            itempool += ["ITEM"]
        else:
            self.multiworld.push_precollected(self.create_item("ITEM"))
        if self.options.rando_fight_button:
            itempool.append("FIGHT")
        if not self.options.rando_jump:
            itempool.remove("Jump")
            self.multiworld.push_precollected(self.create_item("Jump"))
        if not self.options.rando_dog_residue:
            itempool.remove("Dog Residue")
            self.get_location("Deploy Dog at Artifact").place_locked_item(self.create_item("Dog Residue"))
        if not self.options.rando_strings:
            itempool.remove("Loose Strings")
            self.multiworld.push_precollected(self.create_item("Loose Strings"))
        if (not self.options.rando_shoot) or self.options.route_required.current_key == "genocide":
            itempool.remove("Yellow Bullets")
            self.multiworld.push_precollected(self.create_item("Yellow Bullets"))
        if (not self.options.rando_shield):
            itempool.remove("Spear Shield")
            self.multiworld.push_precollected(self.create_item("Spear Shield"))
        if self.options.route_required == "genocide":
            itempool = [item for item in itempool if item != "Stained Apron"
                        and item != "Hot Dog...?" and item != "Punch Card"]
        elif self.options.route_required == "neutral":
            itempool = [item for item in itempool if item != "Hot Dog...?"]
        if self.options.route_required == "pacifist" or self.options.route_required == "all_routes":
            itempool += ["Undyne Letter"]
        else:
            itempool.remove("Complete Skeleton")
            itempool.remove("Fish")
            itempool.remove("DT Extractor")
        if self.options.key_hunt:
            itempool += ["Key Piece"] * (self.options.key_pieces.value + self.options.extra_key_pieces.value)
        else:
            itempool += ["Left Home Key"]
            itempool += ["Right Home Key"]
        if not self.options.rando_love or \
                (self.options.route_required != "genocide" and
                 self.options.route_required != "all_routes"):
            itempool = [item for item in itempool if not item == "LOVE"]
        # generate_early turns both off without a Genocide goal.
        if self.options.rando_love:
            itempool += ["LOVE Reduction Trap"] * self.options.love_reduction_traps.value
        if self.options.rando_stats:
            itempool += ["Max HP Reduction Trap"] * self.options.max_hp_reduction_traps.value
            itempool += ["ATK Reduction Trap"] * self.options.atk_reduction_traps.value
            itempool += ["DEF Reduction Trap"] * self.options.def_reduction_traps.value
        if self.options.spare_sanity == 2 and self.options.route_required != "genocide":
            itempool += ["Ruins Spare"] * math.ceil(self.options.spare_sanity_max.value /
                                                    self.options.spare_sanity_pack_size.value)
            itempool += ["Snowdin Spare"] * math.ceil(self.options.spare_sanity_max.value /
                                                      self.options.spare_sanity_pack_size.value)
            itempool += ["Waterfall Spare"] * math.ceil(self.options.spare_sanity_max.value /
                                                        self.options.spare_sanity_pack_size.value)
            itempool += ["Hotland Spare"] * math.ceil(self.options.spare_sanity_max.value /
                                                      self.options.spare_sanity_pack_size.value)
        elif self.options.spare_sanity == 1:
            self.multiworld.push_precollected(self.create_item("Ruins Spare"))
            self.multiworld.push_precollected(self.create_item("Snowdin Spare"))
            self.multiworld.push_precollected(self.create_item("Waterfall Spare"))
            self.multiworld.push_precollected(self.create_item("Hotland Spare"))
        if self.options.kill_sanity != 2 or \
                (self.options.route_required != "genocide" and
                 self.options.route_required != "all_routes"):
            self.multiworld.push_precollected(self.create_item("Ruins Population Pack"))
            self.multiworld.push_precollected(self.create_item("Snowdin Population Pack"))
            self.multiworld.push_precollected(self.create_item("Waterfall Population Pack"))
            self.multiworld.push_precollected(self.create_item("Hotland Population Pack"))
            exclusion_pool.update(exclusion_table["NoKills"])
        else:
            itempool += ["Ruins Population Pack"] * math.ceil(self.options.ruins_kill_count.value/self.options.kill_sanity_pack_size.value)
            itempool += ["Snowdin Population Pack"] * math.ceil(self.options.snowdin_kill_count.value/self.options.kill_sanity_pack_size.value)
            itempool += ["Waterfall Population Pack"] * math.ceil(self.options.waterfall_kill_count.value/self.options.kill_sanity_pack_size.value)
            itempool += ["Hotland Population Pack"] * math.ceil(self.options.hotland_kill_count.value/self.options.kill_sanity_pack_size.value)
        if self.options.ice_traps.value > 0:
            itempool += ["Ice Trap"] * self.options.ice_traps.value
        if self.options.chaos_trap_types.value:
            trap_names = [chaos_traps[key] for key in sorted(self.options.chaos_trap_types.value)]
            itempool += self.random.choices(trap_names, k=self.options.chaos_traps.value)
        if self.options.procedural_spell_amount.value > 0:
            for x in range(self.options.procedural_spell_amount.value):
                itempool += ["Procedural Spell "+str(x+1)]
        if not self.options.rando_stats or \
                (self.options.route_required != "genocide" and
                 self.options.route_required != "all_routes"):
            itempool = [item for item in itempool if not (item == "ATK Up" or item == "DEF Up" or item == "HP Up")]
        if self.options.temy_include:
            itempool += ["temy armor"]
        if self.options.no_equips:
            itempool = [item for item in itempool if item not in required_armor and item not in required_weapons]
        else:
            if self.options.prog_armor:
                itempool = [item if (item not in required_armor and not item == "temy armor") else
                            "Progressive Armor" for item in itempool]
            if self.options.prog_weapons:
                itempool = [item if item not in required_weapons else "Progressive Weapons" for item in itempool]
        if self.options.route_required == "genocide" or \
                self.options.route_required == "all_routes":
            if not self.options.only_flakes:
                itempool += ["Snowman Piece"] * 2
            if not self.options.no_equips:
                itempool = ["Real Knife" if item == "Worn Dagger" else "The Locket"
                            if item == "Heart Locket" else item for item in itempool]
        if self.options.only_flakes:
            itempool = [item for item in itempool if item not in non_key_items]

        if self.options.starting_area.current_key.title() == "None":
            pass
        elif self.options.starting_area.current_key.title() == "All":
            all_keys = ["Ruins Key", "Snowdin Key", "Waterfall Key", "Hotland Key"]
            for item in all_keys:
                itempool.remove(item)
                self.multiworld.push_precollected(self.create_item(item))
        else:
            starting_key = self.options.starting_area.current_key.title() + " Key"
            itempool.remove(starting_key)
            self.multiworld.push_precollected(self.create_item(starting_key))
        # Choose locations to automatically exclude based on settings
        exclusion_pool.update(exclusion_table[self.options.route_required.current_key])
        if not self.options.rando_love or \
                (self.options.route_required != "genocide" and
                 self.options.route_required != "all_routes"):
            exclusion_pool.update(exclusion_table["NoLove"])
        if not self.options.rando_stats or \
                (self.options.route_required != "genocide" and
                 self.options.route_required != "all_routes"):
            exclusion_pool.update(exclusion_table["NoStats"])

        # Choose locations to automatically exclude based on settings
        exclusion_checks = set()
        exclusion_checks.update([])
        exclusion_rules(self.multiworld, self.player, exclusion_checks)

        # Convert itempool into real items
        completed_itempool = [item for item in map(lambda itm_name: self.create_item(itm_name), itempool)]
        # Fill remaining items with randomly generated junk or Temmie Flakes
        re_gen_passthrough = getattr(self.multiworld, "re_gen_passthrough", {})
        ut_slot_data = (
            re_gen_passthrough[self.game]
            if re_gen_passthrough and self.game in re_gen_passthrough
            else None
        )
        unfilled_count = len(self.multiworld.get_unfilled_locations(self.player))
        if ut_slot_data is None or "hub_shop_count" not in ut_slot_data:
            overflow = len(completed_itempool) + self.options.guaranteed_filler.value - unfilled_count
            self.hub_shop_count = max(self.options.hub_shop_minimum.value, overflow)
        region = self.get_region("room_area1")
        for counter in range(1, self.hub_shop_count + 1):
            region.locations.append(UndertaleERLocation(self.player, f"Hub Shop {counter}", counter, region))
        completed_itempool.extend(
            self.create_filler() for _ in range(unfilled_count + self.hub_shop_count - len(completed_itempool))
        )

        self.multiworld.itempool += completed_itempool
    
    def set_rules(self) -> None:
        set_er_location_rules(self)

    def create_regions(self):
        create_er_regions_vanilla(self)

    def connect_entrances(self) -> None:
        re_gen_passthrough = getattr(self.multiworld, "re_gen_passthrough", {})
        ut_slot_data = (
            re_gen_passthrough[self.game]
            if re_gen_passthrough and self.game in re_gen_passthrough
            else None
        )
        if ut_slot_data is not None and ut_slot_data.get("entrance_rando") and "Entrance Rando" in ut_slot_data:
            self.entrance_pairings = apply_er_pairings(self, ut_slot_data["Entrance Rando"])
        elif self.options.entrance_rando.value:
            self.entrance_pairings = assemble_er(self)
        # Several entrance rules check regions and locations inside plain functions, so Archipelago cannot
        # know which regions they depend on and has to re-check them until nothing changes. The entrance
        # randomizer above refuses to run in this mode.
        self.explicit_indirect_conditions = False

    def extend_hint_information(self, hint_data: Dict[int, Dict[int, str]]) -> None:
        if self.entrance_pairings:
            hint_data[self.player] = er_hint_text(self)

    def fill_slot_data(self):
        slot_data = self._get_undertale_data()
        if self.options.monster_randomization:
            slot_data["Monster Encounters"] = [list(pair) for pair in self.encounters.items()]
        if self.options.music_shuffle:
            music_random = Random(f"{self.multiworld.seed_name}/{self.player}/music")
            slot_data["Music"] = [
                [song, replacement]
                for pool in _MUSIC_POOLS
                for song, replacement in zip(pool, music_random.sample(pool, len(pool)))
            ]
        temp_list: List = []
        for spl in self.procedural_spells_list:
            temp_list.append([spl.effect_one, spl.effect_two, spl.soul_mode_length, spl.tp_cost, spl.lv_add, spl.lv_sub, spl.lv_mult, spl.lv_div, 
                                              spl.hp_add, spl.hp_sub, spl.hp_mult, spl.hp_div, spl.atk_add, spl.atk_sub, spl.atk_mult, spl.atk_div, 
                                              spl.def_add, spl.def_sub, spl.def_mult, spl.def_div, spl.target_def_add, spl.target_def_sub, spl.target_def_mult, spl.target_def_div, 
                                              spl.total_add, spl.total_sub, spl.total_mult, spl.total_div])
        slot_data["Procedural_Spells"] = temp_list
        slot_data["Locked Doors"] = self.all_door_locks
        slot_data["hub_shop_count"] = self.hub_shop_count
        if self.options.entrance_rando.value:
            slot_data["Entrance Rando"] = [list(pair) for pair in self.entrance_pairings]
        return slot_data

    def create_item(self, name: str) -> Item:
        from .Items import item_table
        item_data = item_table[name]
        item = UndertaleItem(name, item_data.classification, item_data.code, self.player)
        return item

    def format_spoiler_spell_math(self, math_add: float, math_sub: float, math_div: float, math_mult: float, math_name: str, math_base_name: str) -> str:
                list_as_string = ""
                if (math_mult != 1 or math_div != 1) and (math_add != 0 or math_sub != 0):
                    list_as_string += f"    {math_name}: ({math_base_name}"
                else:
                    list_as_string += f"    {math_name}: {math_base_name}"
                if math_add > 0:
                    list_as_string += f" + {math_add}"
                if math_sub > 0:
                    list_as_string += f" - {math_sub}"
                if math_mult != 1 or math_div != 1:
                    if math_add != 0 or math_sub != 0:
                        list_as_string += f")"
                    if math_mult != 1:
                        list_as_string += f" * "
                        if math_div != 1:
                            list_as_string += f"({math_mult} / {max(1, math_div)})"
                        else:
                            list_as_string += f"{math_mult}"
                    else:
                        list_as_string += f" / {max(1, math_div)}"
                list_as_string += f"\n"
                return list_as_string

    def gen_random_spell_stats(self, add_range: List[int], sub_range: List[int], mult_range: List[int], div_range: List[int]) -> List[int]:
                            _mult = max(0, self.random.randint(mult_range[0], mult_range[1]))
                            _add = 0
                            _sub = 0
                            _div = 1
                            _add = max(0, self.random.randint(add_range[0], add_range[1]))
                            _sub = max(0, self.random.randint(sub_range[0], sub_range[1]))
                            if _sub > _add:
                                _sub -= _add
                                _add = 0
                            elif _sub < _add:
                                _add -= _sub
                                _sub = 0
                            elif _sub == _add:
                                _sub = 0
                                _add = 0
                            _div = max(1, self.random.randint(div_range[0], div_range[1]))
                            if _mult == _div:
                                _div = 1
                                _mult = 1
                            return [_mult, _add, _sub, _div]

    def write_spoiler(self, spoiler_handle: typing.TextIO) -> None:
        player_name = self.multiworld.get_player_name(self.player)
        if len(self.all_door_locks) > 0:
            spoiler_handle.write(f"\n\nLocked Doors ({player_name}): ")
            list_as_string = ""
            for item in self.all_door_locks:
                list_as_string += f"{item}, "
            list_as_string = list_as_string.removesuffix(", ")
            spoiler_handle.write(list_as_string)
        if len(self.entrance_pairings) > 0:
            spoiler_handle.write(f"\n\nRandomized Entrances ({player_name}):\n")
            seen_pairs: set[tuple[str, str]] = set()
            for src, dst in self.entrance_pairings:
                if (dst, src) in seen_pairs:
                    continue
                seen_pairs.add((src, dst))
                spoiler_handle.write(f"  {src} <=> {dst}\n")
        if len(self.procedural_spells_list) > 0:
            spoiler_handle.write(f"\n\nProcedural Spells ({player_name}): \n")
            list_as_string = " All spell totals are rounded down, and cannot be lower than zero.\n"
            i = 1
            for item in self.procedural_spells_list:
                list_as_string += f"  Spell {str(i)}:\n"
                list_as_string += f"    TP Cost: {(item.tp_cost/250.0*100.0)}\n"
                list_as_string += f"    Effect One: {item.effect_one}\n"
                if item.effect_two != "none":
                    list_as_string += f"    Effect Two (Half Power): {item.effect_two}\n"
                if item.soul_mode_length > 0:
                    list_as_string += f"    Soul Effect Turn Length: {item.soul_mode_length}\n"
                if item.lv_mult > 0:
                    list_as_string += self.format_spoiler_spell_math(item.lv_add, item.lv_sub, item.lv_div, item.lv_mult, "LV Bonus", "LV")
                if item.hp_mult > 0:
                    list_as_string += self.format_spoiler_spell_math(item.hp_add, item.hp_sub, item.hp_div, item.hp_mult, "HP Bonus", "HP")
                if item.atk_mult > 0:
                    list_as_string += self.format_spoiler_spell_math(item.atk_add, item.atk_sub, item.atk_div, item.atk_mult, "ATK Bonus", "ATK")
                if item.def_mult > 0:
                    list_as_string += self.format_spoiler_spell_math(item.def_add, item.def_sub, item.def_div, item.def_mult, "DEF Bonus", "DEF")
                if item.target_def_mult > 0:
                    list_as_string += self.format_spoiler_spell_math(item.target_def_add, item.target_def_sub, item.target_def_div, item.target_def_mult, "Enemy DEF Modifier", "Enemy_DEF")
                if item.total_mult > 0 and (item.total_div != 1 or item.total_sub != 0 or item.total_add != 0 or item.total_mult != 1):
                    list_as_string += self.format_spoiler_spell_math(item.total_add, item.total_sub, item.total_div, item.total_mult, "Total Modifier", "Total")
                i += 1
            spoiler_handle.write(list_as_string)
