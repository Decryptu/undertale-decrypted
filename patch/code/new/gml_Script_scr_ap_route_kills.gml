var kill_area = argument0;
var kill_count = global.flag[202 + kill_area];
var kill_goal = global.kill_amounts[kill_area];
var kill_cap = global.unlocked_buttons[10 + kill_area];
var kill_info = "Walk around where monsters#attack until nobody comes.#" + string(max(0, kill_goal - kill_count)) + " left.";
var kill_state = 0;
if (kill_count >= kill_goal)
{
    kill_state = 1;
    kill_info = "Nobody is left here.";
}
else if (kill_count >= kill_cap)
{
    kill_info = "Monsters hide for now.#Receive more " + scr_ap_route_area_name(kill_area) + "#Population Packs.";
}
else if (kill_area == 3)
{
    kill_info = "Hotland and the CORE count#together. " + string(kill_goal - kill_count) + " left.#Finish before Mettaton.";
}
scr_ap_route_add("Monsters", kill_state, string(kill_count) + "/" + string(kill_goal), kill_info);
