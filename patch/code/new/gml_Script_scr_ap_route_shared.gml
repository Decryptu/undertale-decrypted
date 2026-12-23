var shared_area = argument0;
if (shared_area > 3)
{
    exit;
}
if (global.ap_route_limit)
{
    var limit_state = 3;
    if (global.flag[202 + shared_area] >= (global.kill_amounts[shared_area] - 3))
    {
        limit_state = 0;
    }
    scr_ap_route_add("Kill limit", limit_state, string(global.flag[202 + shared_area]) + "/" + string(global.kill_amounts[shared_area]), "Do not empty this area.#Reaching this number of kills#is a GAME OVER on this route.");
}
if (global.ap_route_spares)
{
    var spare_count = global.flag[800 + shared_area];
    var spare_cap = global.unlocked_buttons[15 + shared_area];
    var spare_state = 3;
    if (spare_count >= spare_cap)
    {
        spare_state = 1;
    }
    scr_ap_route_add("Spares", spare_state, string(spare_count) + "/" + string(spare_cap), "Each monster you spare here is#a check, up to the Spare items#you have received.");
}
