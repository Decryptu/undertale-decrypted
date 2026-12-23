scr_ap_route_init();
if (!global.ap_route_popup)
{
    exit;
}
var in_battle = instance_exists(obj_battlecontroller);
var popup_shown = 0;
if (in_battle)
{
    popup_shown = global.myfight == 0 && global.mnfight == 0;
}
else if (instance_exists(obj_mainchara) && instance_exists(obj_overworldcontroller))
{
    popup_shown = global.interact == 0;
}
if (!popup_shown)
{
    global.ap_route_alpha = 0;
    global.ap_route_refresh = 0;
    exit;
}
if (global.ap_route_refresh <= 0 || global.ap_route_room != room)
{
    global.ap_route_refresh = 10;
    global.ap_route_room = room;
    scr_ap_route_popup_build();
}
global.ap_route_refresh -= 1;
if (global.ap_route_lines == 0)
{
    exit;
}
var unit = display_get_gui_width() / 320;
scr_setfont(fnt_small);
draw_set_halign(fa_left);
draw_set_valign(fa_top);
var popup_w = string_width(global.ap_route_title);
for (var i = 0; i < global.ap_route_lines; i += 1)
{
    popup_w = max(popup_w, string_width(global.ap_route_line[i]));
}
popup_w += 14;
var popup_h = 19 + (global.ap_route_lines * 9);
var alpha_goal = 1;
if (!in_battle)
{
    if (((obj_mainchara.x + 20) - view_xview[0]) > 0 && (obj_mainchara.x - view_xview[0]) < (popup_w + 14) && (obj_mainchara.y - view_yview[0]) < (popup_h + 14))
    {
        alpha_goal = 0.3;
    }
}
if (global.ap_route_alpha < alpha_goal)
{
    global.ap_route_alpha = min(alpha_goal, global.ap_route_alpha + 0.1);
}
else
{
    global.ap_route_alpha = max(alpha_goal, global.ap_route_alpha - 0.1);
}
draw_set_alpha(global.ap_route_alpha);
draw_set_color(c_white);
ossafe_fill_rectangle(6 * unit, 6 * unit, (6 + popup_w) * unit, (6 + popup_h) * unit);
draw_set_color(c_black);
ossafe_fill_rectangle(8 * unit, 8 * unit, (4 + popup_w) * unit, (4 + popup_h) * unit);
draw_set_color(c_yellow);
draw_text_transformed(13 * unit, 12 * unit, global.ap_route_title, unit, unit, 0);
for (var i = 0; i < global.ap_route_lines; i += 1)
{
    draw_set_color(global.ap_route_line_color[i]);
    draw_text_transformed(13 * unit, (22 + (i * 9)) * unit, global.ap_route_line[i], unit, unit, 0);
}
draw_set_alpha(1);
draw_set_color(c_white);
