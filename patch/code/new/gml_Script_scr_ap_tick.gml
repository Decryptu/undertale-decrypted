if (current_time >= global.ap_modifier_poll)
{
    global.ap_modifier_poll = current_time + 1000;
    scr_ap_modifiers();
    scr_ap_route_init();
    global.ap_route_limit = file_exists("neutral.route");
    global.ap_route_spares = file_exists("spare_sanity.flag");
}
scr_ap_enemy_damage();
if (current_time >= global.ap_event_poll)
{
    global.ap_event_poll = current_time + 250;
    scr_ap_event("Visit " + room_get_name(room));
    scr_ap_boss_check();
    scr_ap_events_flush();
}
if (instance_exists(obj_battler) || instance_exists(obj_battlecontroller))
{
    global.ap_ambush = 0;
}
if (!instance_exists(obj_mainchara) || instance_exists(obj_battlecontroller) || global.interact != 0)
{
    exit;
}
if (global.ap_ambush)
{
    global.encounter = 1000000;
}
if (global.ap_repel_time > 0)
{
    global.ap_repel_time -= 1;
    if (!global.ap_ambush)
    {
        global.encounter = 0;
    }
}
if (global.ap_swift_time > 0)
{
    global.ap_swift_time -= 1;
}
if (global.ap_dark_time > 0)
{
    global.ap_dark_time -= 1;
}
if (global.ap_dog_time > 0)
{
    global.ap_dog_time -= 1;
}
if (global.ap_flip_time > 0)
{
    global.ap_flip_time -= 1;
    global.ap_flipped = 1;
    ap_raw_up = up;
    ap_raw_down = down;
    ap_raw_left = left;
    ap_raw_right = right;
    up = ap_raw_down;
    down = ap_raw_up;
    left = ap_raw_right;
    right = ap_raw_left;
}
