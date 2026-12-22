if (x > -999)
{
    if (laid_out_x != lock_x)
    {
        laid_out_x = lock_x;
        scr_ap_lock_layout();
    }
    depth = lock_depth;
}
if (instance_exists(obj_mainchara))
{
    var my_name_1 = room_get_name(room) + " <-> " + room_get_name(second_room_id);
    var my_name_2 = room_get_name(second_room_id) + " <-> " + room_get_name(room);
    if (obj_mainchara.x < (lock_x + 60) && obj_mainchara.x > (lock_x - 60) && obj_mainchara.y < (lock_y + 60) && obj_mainchara.y > (lock_y - 60))
    {
        if (!added_item_send)
        {
            added_item_send = 1;
            if (!scr_ap_has_added_doorlock_text(my_name_1) || !scr_ap_has_added_doorlock_text(my_name_2))
            {
                file = file_text_open_append("doorcheck.doorspot");
                file_text_write_string(file, my_name_1);
                file_text_writeln(file);
                file_text_write_string(file, my_name_2);
                file_text_writeln(file);
                file_text_close(file);
            }
        }
    }
}
