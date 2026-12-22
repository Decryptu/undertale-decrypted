global.ap_chat_open = 0;
global.ap_chat_count = 0;
if (!variable_global_exists("ap_events"))
{
    global.ap_events = ds_map_create();
    global.ap_music = ds_map_create();
}
ds_map_clear(global.ap_events);
ds_map_clear(global.ap_music);
global.ap_option_poll = 0;
global.ap_modifier_poll = 0;
global.ap_event_poll = 0;
global.ap_last_battle = 0;
global.ap_encounter_rate = 100;
global.ap_gold_rate = 100;
global.ap_enemy_damage = 100;
global.ap_walk_speed = 100;
global.ap_enemy_health = 100;
global.ap_walk_rest = 0;
global.ap_swift_time = 0;
global.ap_repel_time = 0;
global.ap_lucky_battles = 0;
global.ap_hp_seen = -1;
global.ap_damage_rest = 0;
global.ap_ambush = 0;
global.ap_flip_time = 0;
global.ap_dark_time = 0;
global.ap_dog_time = 0;
global.ap_flipped = 0;
