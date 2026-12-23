var area_room = room_get_name(room);
if (area_room == "room_area1")
{
    return -1;
}
if (string_pos("room_truelab", area_room) == 1)
{
    return 6;
}
if (string_pos("room_castle", area_room) == 1 || string_pos("room_asghouse", area_room) == 1 || string_pos("_final", area_room) > 0 || area_room == "room_asgoreroom" || area_room == "room_lastruins_corridor" || area_room == "room_sanscorridor")
{
    if (string_pos("room_water", area_room) != 1 && string_pos("room_fire", area_room) != 1)
    {
        return 5;
    }
}
if (string_pos("room_fire_core", area_room) == 1 && area_room != "room_fire_coreview2")
{
    return 4;
}
if (area_room == "room_fire_shootguy_5")
{
    return 4;
}
if (string_pos("room_fire", area_room) == 1 || area_room == "room_shop3" || area_room == "room_shop4")
{
    return 3;
}
if (string_pos("room_water", area_room) == 1 || area_room == "room_shop2" || area_room == "room_shop5")
{
    return 2;
}
if (string_pos("room_tundra", area_room) == 1 || area_room == "room_icecave1" || area_room == "room_fogroom" || area_room == "room_dogshrine" || area_room == "room_shop1")
{
    return 1;
}
if (string_pos("room_ruins", area_room) == 1 || string_pos("room_area1", area_room) == 1 || string_pos("room_torhouse", area_room) == 1 || string_pos("room_basement", area_room) == 1)
{
    return 0;
}
if (area_room == "room_torielroom" || area_room == "room_asrielroom" || area_room == "room_kitchen")
{
    return 0;
}
return -1;
