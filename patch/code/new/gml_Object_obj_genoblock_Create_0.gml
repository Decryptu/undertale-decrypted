go = 0;
if (room == room_tundra_town)
{
    if (scr_murderlv() && global.flag[27] == 0 && (global.kill_amounts[1] - global.flag[203]) > 0)
    {
        go = 1;
    }
    else
    {
        instance_destroy();
    }
}
else if (room == room_fire_core_metttest)
{
    if (scr_murderlv() && global.flag[27] == 0 && (global.kill_amounts[3] - global.flag[205]) > 0)
    {
        go = 1;
    }
    else
    {
        instance_destroy();
    }
}
else
{
    instance_destroy();
}
con = 0;
