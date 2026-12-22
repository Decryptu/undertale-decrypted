if (lock_check <= 0)
{
    locked = scr_ap_doorlock_check(room_get_name(room), room_get_name(second_room_id));
    lock_check = 15;
}
lock_check -= 1;
if (locked)
{
    x = lock_x;
    y = lock_y;
    global.room_has_locked_door = 1;
}
else
{
    x = -9999;
    y = -9999;
}
visible = true;
event_inherited();
