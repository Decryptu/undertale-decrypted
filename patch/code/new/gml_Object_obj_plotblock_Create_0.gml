myplt = 0;
myinteract = 0;
talkedto = 0;
if (room == room_area1)
{
    myplt = -1;
    if (x == 300)
    {
        myplt = -4;
        image_blend = #6E3374;
    }
    if (x == 379)
    {
        myplt = -5;
        image_blend = c_white;
    }
    if (x == 458)
    {
        myplt = -6;
        image_blend = #8BE0FF;
    }
    if (x == 537)
    {
        myplt = -7;
        image_blend = #CA1919;
    }
    sprite_index = spr_close_ap_door;
    if (global.unlocked_buttons[-myplt] == 3)
    {
        instance_destroy(-1);
    }
}
else
{
    if (room == room_ruinsexit)
    {
        instance_destroy(-1);
    }
    if (room == room_tundra_sanshouse)
    {
        myplt = 3;
    }
    if (room == room_fogroom)
    {
        instance_destroy(-1);
    }
    if (room == room_water_friendlyhub)
    {
        myplt = 4;
    }
    if (room == room_fire2)
    {
        instance_destroy(-1);
    }
    if (room == room_fire_lab1)
    {
        myplt = 6;
    }
    if (room == room_fire_turn)
    {
        instance_destroy(-1);
    }
    if (room == room_fire_mewmew2)
    {
        instance_destroy(-1);
    }
    if (room == room_fire_precore)
    {
        instance_destroy(-1);
    }
    if (room == room_fire_core_premett)
    {
        instance_destroy(-1);
    }
    if (global.gotplot[myplt] == "Used")
    {
        instance_destroy();
    }
}
event_inherited();
