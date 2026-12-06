touched = 0;
my_wall = instance_create(x, y, obj_lockbox_wall);
my_wall.image_xscale = image_xscale;
my_wall.image_yscale = image_yscale;
if (room == room_area1)
{
    my_wall.second_room_id = 216;
}
if (room == room_tundra_town && x < 1000)
{
    my_wall.second_room_id = 311;
}
if (room == room_tundra_town && x > (room_width - 80))
{
    my_wall.second_room_id = 81;
}
if (room == room_fogroom)
{
    my_wall.second_room_id = 68;
}
if (room == room_tundra_iceexit)
{
    my_wall.second_room_id = 265;
}
if (room == room_icecave1)
{
    my_wall.second_room_id = 65;
}
if (room == room_water_bird)
{
    my_wall.second_room_id = 116;
}
if (room == room_water_friendlyhub)
{
    my_wall.second_room_id = 99;
}
if (room == room_water_shop)
{
    my_wall.second_room_id = 312;
}
if (room == room_fire_hotelfront_2)
{
    my_wall.second_room_id = 313;
}
if (room == room_fire_hotelfront_1)
{
    my_wall.second_room_id = 187;
}
if (room == room_fire_elevator_r3)
{
    my_wall.second_room_id = 181;
}
if (room == room_fire_precore)
{
    my_wall.second_room_id = 183;
}
if (room == room_fire_hotellobby)
{
    my_wall.second_room_id = 188;
}
if (room == room_asghouse1)
{
    my_wall.second_room_id = 226;
}
if (room == room_basement1_final)
{
    my_wall.second_room_id = 220;
}
if (room == room_castle_finalshoehorn)
{
    my_wall.second_room_id = 235;
}
if (room == room_castle_throneroom)
{
    my_wall.second_room_id = 232;
}
if (room == room_water_temvillage)
{
    my_wall.second_room_id = 315;
}
if (room == room_dogshrine)
{
    my_wall.second_room_id = 76;
}
if (room == room_tundra_sanshouse)
{
    my_wall.second_room_id = 335;
}
