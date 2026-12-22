if (global.ap_chat_open != 1)
{
    exit;
}
if (current_time >= global.ap_chat_refresh)
{
    global.ap_chat_refresh = current_time + 250;
    global.ap_chat_count = 0;
    if (file_exists("ap_chat.txt"))
    {
        var chat_file = file_text_open_read("ap_chat.txt");
        if (chat_file >= 0)
        {
            while (!file_text_eof(chat_file) && global.ap_chat_count < 200)
            {
                global.ap_chat_lines[global.ap_chat_count] = file_text_read_string(chat_file);
                global.ap_chat_count += 1;
                file_text_readln(chat_file);
            }
            file_text_close(chat_file);
        }
    }
}
var gui_w = display_get_gui_width();
var gui_h = display_get_gui_height();
var scale = max(0.5, min(gui_w / 640, gui_h / 480));
var inset = 24 * scale;
var line_height = 22 * scale;
var rows = max(1, floor((gui_h - (2 * inset)) / line_height) - 4);
global.ap_chat_scroll = clamp(global.ap_chat_scroll, 0, ceil(max(0, global.ap_chat_count - rows) / rows));
var first = max(0, global.ap_chat_count - (rows * (global.ap_chat_scroll + 1)));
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
var width = (gui_w - (2 * left)) / scale;
draw_text_transformed(left, top, "CHAT   Enter send   Esc close   PgUp/PgDn scroll", scale, scale, 0);
for (var row_index = 0; row_index < rows && (first + row_index) < global.ap_chat_count; row_index += 1)
{
    var label = global.ap_chat_lines[first + row_index];
    var label_scale = min(scale, (scale * width) / max(1, string_width(label)));
    draw_text_transformed(left, top + ((1.5 + row_index) * line_height), label, label_scale, scale, 0);
}
var typed = global.ap_chat_text;
if ((current_time div 400) % 2)
{
    typed += "_";
}
if (global.ap_chat_text == "" && !file_exists("connected"))
{
    typed = "Not connected.";
}
while (string_width("> " + string_replace_all(typed, "#", "\#")) > width)
{
    typed = string_delete(typed, 1, 1);
}
draw_set_color(c_yellow);
draw_text_transformed(left, gui_h - inset - (1.4 * line_height), "> " + string_replace_all(typed, "#", "\#"), scale, scale, 0);
draw_set_color(c_white);
