global.ap_route_count = 0;
var build_area = argument0;
var build_route = scr_ap_route_current();
var build_key = min(build_area, 3);
if (build_area < 5 && global.unlocked_buttons[4 + build_key] == 0 && global.roomrando == 0 && scr_ap_route_area() != build_area)
{
    scr_ap_route_add(scr_ap_route_area_name(build_key) + " Key", 0, "NEEDED", "Receive this key to open the#wall in the first room.");
}
if (build_route == 3)
{
    scr_ap_route_genocide(build_area);
}
else if (build_route == 2)
{
    scr_ap_route_pacifist(build_area);
}
else
{
    scr_ap_route_neutral(build_area);
}
var build_left = 0;
for (var i = 0; i < global.ap_route_count; i += 1)
{
    if (global.ap_route_state[i] == 0)
    {
        build_left += 1;
    }
}
return build_left;
