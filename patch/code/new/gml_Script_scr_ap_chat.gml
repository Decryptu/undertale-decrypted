if (global.ap_chat_open == 0)
{
    if (keyboard_check_pressed(vk_f7) && global.interact == 0 && instance_exists(obj_mainchara) && !instance_exists(obj_battlecontroller) && !global.ap_tracker_open)
    {
        global.interact = 1;
        global.ap_chat_open = 1;
        global.ap_chat_text = "";
        global.ap_chat_scroll = 0;
        global.ap_chat_refresh = 0;
        global.ap_chat_held = 1;
        keyboard_string = "";
        io_clear();
    }
    exit;
}
if (!instance_exists(obj_mainchara) || instance_exists(obj_battlecontroller))
{
    global.ap_chat_open = 0;
    exit;
}
var held = keyboard_check_direct(vk_enter) || keyboard_check_direct(vk_escape) || keyboard_check_direct(vk_f7);
if (global.ap_chat_open == 2)
{
    if (!held)
    {
        global.ap_chat_open = 0;
        if (global.interact == 1)
        {
            global.interact = 0;
        }
    }
}
else
{
    global.ap_chat_text = string_copy(global.ap_chat_text + keyboard_string, 1, 200);
    keyboard_string = "";
    if (keyboard_check_pressed(vk_backspace))
    {
        global.ap_chat_text = string_copy(global.ap_chat_text, 1, string_length(global.ap_chat_text) - 1);
    }
    global.ap_chat_scroll += (keyboard_check_pressed(vk_pageup) - keyboard_check_pressed(vk_pagedown));
    if (!global.ap_chat_held)
    {
        if (keyboard_check_pressed(vk_escape) || keyboard_check_pressed(vk_f7))
        {
            global.ap_chat_open = 2;
        }
        else if (keyboard_check_pressed(vk_enter))
        {
            if (global.ap_chat_text == "")
            {
                global.ap_chat_open = 2;
            }
            else if (file_exists("connected"))
            {
                var say_file = file_text_open_append("ap_say.txt");
                if (say_file >= 0)
                {
                    file_text_write_string(say_file, global.ap_chat_text);
                    file_text_writeln(say_file);
                    file_text_close(say_file);
                    global.ap_chat_text = "";
                    global.ap_chat_scroll = 0;
                }
            }
        }
    }
}
global.ap_chat_held = held;
try_up = 0;
try_down = 0;
try_left = 0;
try_right = 0;
for (var key = 8; key < 255; key += 1)
{
    keyboard_clear(key);
}
