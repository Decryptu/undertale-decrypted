if (!variable_global_exists("ap_tracker_open"))
{
    global.ap_tracker_open = 0;
    global.ap_tracker_first = 0;
    global.ap_tracker_refresh = 0;
}
if (keyboard_check_pressed(vk_f6))
{
    global.ap_tracker_open = !global.ap_tracker_open;
    global.ap_tracker_first = 0;
    global.ap_tracker_refresh = 0;
}
if (!global.ap_tracker_open)
{
    exit;
}
if (current_time >= global.ap_tracker_refresh)
{
    global.ap_tracker_refresh = current_time + 1000;
    global.ap_tracker_count = 0;
    if (file_exists("ap_tracker.txt"))
    {
        var tracker_file = file_text_open_read("ap_tracker.txt");
        if (tracker_file >= 0)
        {
            while (!file_text_eof(tracker_file) && global.ap_tracker_count < 1000)
            {
                global.ap_tracker_lines[global.ap_tracker_count] = file_text_read_string(tracker_file);
                global.ap_tracker_count += 1;
                file_text_readln(tracker_file);
            }
            file_text_close(tracker_file);
        }
    }
}
var gui_w = display_get_gui_width();
var gui_h = display_get_gui_height();
var scale = max(0.5, min(gui_w / 640, gui_h / 480));
var inset = 24 * scale;
var line_height = 22 * scale;
var rows = max(1, floor((gui_h - (2 * inset)) / line_height) - 3);
var page_delta = keyboard_check_pressed(vk_pagedown) - keyboard_check_pressed(vk_pageup);
global.ap_tracker_first = clamp(global.ap_tracker_first + (page_delta * rows), 0, max(0, global.ap_tracker_count - rows));
draw_set_alpha(1);
draw_set_halign(fa_left);
draw_set_valign(fa_top);
draw_set_font(fnt_maintext);
draw_set_color(c_white);
draw_rectangle(inset, inset, gui_w - inset, gui_h - inset, false);
draw_set_color(c_black);
draw_rectangle(inset + 2, inset + 2, gui_w - inset - 2, gui_h - inset - 2, false);
draw_set_color(c_white);
var left = inset + (12 * scale);
var top = inset + (10 * scale);
draw_text_transformed(left, top, "TRACKER   F6 close   PgUp/PgDn scroll", scale, scale, 0);
if (global.ap_tracker_count == 0)
{
    draw_text_transformed(left, top + (2 * line_height), "Connect to Archipelago to load the tracker.", scale, scale, 0);
}
for (var row_index = 0; row_index < rows && (global.ap_tracker_first + row_index) < global.ap_tracker_count; row_index += 1)
{
    var label = global.ap_tracker_lines[global.ap_tracker_first + row_index];
    var label_scale = min(scale, (gui_w - (2 * left)) / max(1, string_width(label)));
    draw_text_transformed(left, top + ((2 + row_index) * line_height), label, label_scale, scale, 0);
}
