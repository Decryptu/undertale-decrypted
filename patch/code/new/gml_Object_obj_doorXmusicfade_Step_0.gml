if (room == room_tundra_sanshouse)
{
    if (obj_kitchenchecker.level == 0)
    {
        my_wall.lock_x = x;
        my_wall.lock_y = y;
    }
    else
    {
        my_wall.lock_x = -9999;
        my_wall.lock_y = -9999;
        show_message(obj_kitchenchecker.level);
    }
}
