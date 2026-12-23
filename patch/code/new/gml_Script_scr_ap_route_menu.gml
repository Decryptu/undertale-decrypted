var panel_x = 94 + xx;
var panel_r = 304 + xx;
var panel_y = view_yview[view_current];
var route = scr_ap_route_current();
var area_count = 6;
if (route == 2)
{
    area_count = 7;
}
var row_count = 0;
var row_name = undefined;
var row_value = undefined;
var row_state = undefined;
var row_info = undefined;
var problem = scr_ap_route_problem();
if (global.menuno == 913)
{
    row_name[0] = "Route";
    row_value[0] = scr_ap_route_name(route);
    row_state[0] = 0;
    row_info[0] = "Press [Z] to pick the route to#follow. This only changes the#list, not the route of this file.";
    row_name[1] = "Popup";
    row_value[1] = "OFF";
    row_info[1] = "Press [Z] to show what is left#in a corner while you walk, and#how to spare monsters in battle.";
    if (global.ap_route_popup)
    {
        row_value[1] = "ON";
    }
    row_state[1] = 0;
    row_count = 2;
    for (var a = 0; a < area_count; a += 1)
    {
        var left_count = scr_ap_route_build(a);
        row_name[row_count] = scr_ap_route_area_name(a);
        row_state[row_count] = 0;
        row_value[row_count] = string(left_count) + " LEFT";
        row_info[row_count] = "Press [Z] to see the list.";
        if (left_count == 0)
        {
            row_state[row_count] = 1;
            row_value[row_count] = "CLEAR";
            row_info[row_count] = "Nothing here blocks this route.#Press [Z] to see the list.";
        }
        if (problem != "")
        {
            row_info[row_count] = problem;
        }
        row_count += 1;
    }
}
else
{
    scr_ap_route_build(global.ap_route_page);
    row_count = global.ap_route_count;
    for (var a = 0; a < row_count; a += 1)
    {
        row_name[a] = global.ap_route_item[a];
        row_value[a] = global.ap_route_value[a];
        row_state[a] = global.ap_route_state[a];
        row_info[a] = global.ap_route_info[a];
    }
}
global.ap_route_row = clamp(global.ap_route_row, 0, row_count - 1);
draw_set_alpha(1);
draw_set_halign(fa_left);
draw_set_color(c_white);
ossafe_fill_rectangle(panel_x, panel_y + 1, panel_r, panel_y + 27);
ossafe_fill_rectangle(panel_x, panel_y + 24, panel_r, panel_y + 183);
ossafe_fill_rectangle(16 + xx, panel_y + 180, panel_r, panel_y + 235);
draw_set_color(c_black);
ossafe_fill_rectangle(panel_x + 3, panel_y + 4, panel_r - 3, panel_y + 24);
ossafe_fill_rectangle(panel_x + 3, panel_y + 27, panel_r - 3, panel_y + 180);
ossafe_fill_rectangle(19 + xx, panel_y + 183, panel_r - 3, panel_y + 232);
scr_setfont(fnt_maintext);
draw_set_color(c_yellow);
draw_set_halign(fa_center);
if (global.menuno == 913)
{
    draw_text((panel_x + panel_r) / 2, panel_y + 6, "ROUTE");
}
else
{
    draw_text((panel_x + panel_r) / 2, panel_y + 6, scr_ap_route_area_name(global.ap_route_page));
    draw_sprite_ext(spr_tilearrow, 0, panel_x + 24, panel_y + 14, 1, 1, 180, c_white, 1);
    draw_sprite_ext(spr_tilearrow, 0, panel_r - 24, panel_y + 14, 1, 1, 0, c_white, 1);
}
for (var a = 0; a < row_count; a += 1)
{
    var row_y = panel_y + 30 + (a * 16);
    draw_set_halign(fa_left);
    draw_set_color(c_white);
    if (row_state[a] == 1 || row_state[a] == 3)
    {
        draw_set_color(c_gray);
    }
    scr_setfont(fnt_maintext);
    draw_text(panel_x + 22, row_y, row_name[a]);
    if (row_state[a] == 1)
    {
        draw_set_color(c_yellow);
    }
    if (row_state[a] == 2)
    {
        draw_set_color(c_red);
    }
    scr_setfont(fnt_small);
    draw_set_halign(fa_right);
    draw_text(panel_r - 10, row_y + 4, row_value[a]);
}
draw_set_halign(fa_left);
scr_setfont(fnt_maintext);
draw_set_color(c_white);
if (problem != "" && global.menuno == 913 && global.ap_route_row > 1)
{
    draw_set_color(c_red);
}
draw_text(24 + xx, panel_y + 184, row_info[global.ap_route_row]);
draw_set_color(c_white);
draw_sprite(spr_heartsmall, 0, panel_x + 10, panel_y + 34 + (global.ap_route_row * 16));
if (keyboard_check_pressed(vk_up) && global.ap_route_row > 0)
{
    global.ap_route_row -= 1;
    snd_play(snd_squeak);
}
if (keyboard_check_pressed(vk_down) && global.ap_route_row < (row_count - 1))
{
    global.ap_route_row += 1;
    snd_play(snd_squeak);
}
if (global.menuno == 914)
{
    var page_move = keyboard_check_pressed(vk_right) - keyboard_check_pressed(vk_left);
    if (page_move != 0)
    {
        global.ap_route_page = (global.ap_route_page + page_move + area_count) % area_count;
        global.ap_route_row = 0;
        snd_play(snd_squeak);
    }
    if (control_check_pressed(1))
    {
        global.menuno = 913;
        global.ap_route_row = 2 + global.ap_route_page;
    }
}
else if (control_check_pressed(1))
{
    global.menuno = 0;
}
else if (control_check_pressed(0))
{
    snd_play(snd_select);
    if (global.ap_route_row == 0)
    {
        global.custom_savedata[900] = (route % 3) + 1;
    }
    else if (global.ap_route_row == 1)
    {
        global.ap_route_popup = !global.ap_route_popup;
        ossafe_ini_open("config.ini");
        ini_write_real("RouteHelper", "popup", global.ap_route_popup);
        ossafe_ini_close();
        ossafe_savedata_save();
    }
    else
    {
        global.ap_route_page = global.ap_route_row - 2;
        global.ap_route_row = 0;
        global.menuno = 914;
    }
}
global.ap_route_refresh = 0;
