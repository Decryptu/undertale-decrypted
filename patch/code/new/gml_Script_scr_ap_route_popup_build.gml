global.ap_route_lines = 0;
var popup_area = scr_ap_route_area();
var popup_route = scr_ap_route_current();
global.ap_route_title = scr_ap_route_name(popup_route);
if (scr_ap_route_problem() != "")
{
    scr_ap_route_line("Route lost! See C, ROUTE.", 255);
}
if (instance_exists(obj_battlecontroller))
{
    if (popup_route == 3)
    {
        var battle_area = min(popup_area, 3);
        if (global.flag[200] >= 202 && global.flag[200] <= 205)
        {
            battle_area = global.flag[200] - 202;
            scr_ap_route_line("Killed " + string(global.flag[202 + battle_area]) + "/" + string(global.kill_amounts[battle_area]), 16777215);
        }
        scr_ap_route_line("Do not spare or flee bosses", 16777215);
        exit;
    }
    var hints_seen = "|";
    for (var i = 0; i < 3; i += 1)
    {
        if (global.monster[i] == 1)
        {
            var hint = scr_ap_route_hint(global.monstertype[i]);
            if (hint != "" && string_pos("|" + string(global.monstertype[i]) + "|", hints_seen) == 0)
            {
                hints_seen += (string(global.monstertype[i]) + "|");
                scr_ap_route_line(string(global.monstername[i]) + ": " + hint, 16777215);
            }
        }
    }
    exit;
}
if (popup_area >= 0)
{
    var area_left = scr_ap_route_build(popup_area);
    global.ap_route_title = scr_ap_route_area_name(popup_area);
    for (var pass = 0; pass < 2; pass += 1)
    {
        for (var i = 0; i < global.ap_route_count && global.ap_route_lines < 6; i += 1)
        {
            if (global.ap_route_state[i] == (pass * 3))
            {
                var item_text = global.ap_route_item[i];
                var item_color = 16777215;
                if (string_digits(global.ap_route_value[i]) != "")
                {
                    item_text += (" " + global.ap_route_value[i]);
                }
                if (pass == 1)
                {
                    item_color = 8421504;
                }
                scr_ap_route_line(item_text, item_color);
            }
        }
    }
    if (area_left > 0)
    {
        exit;
    }
    scr_ap_route_line("Clear!", 65535);
}
var area_total = 6;
if (popup_route == 2)
{
    area_total = 7;
}
for (var a = 0; a < area_total; a += 1)
{
    var other_left = scr_ap_route_build(a);
    if (a != popup_area && other_left > 0)
    {
        if (popup_area >= 0)
        {
            scr_ap_route_line("Next: " + scr_ap_route_area_name(a), 16777215);
            exit;
        }
        scr_ap_route_line(scr_ap_route_area_name(a) + " " + string(other_left) + " left", 16777215);
    }
}
