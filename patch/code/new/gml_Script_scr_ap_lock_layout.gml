group_x1 = lock_x;
group_y1 = lock_y;
group_x2 = lock_x + (20 * image_xscale);
group_y2 = lock_y + (20 * image_yscale);
group_leader = 1;
var me = id;
var my_room = second_room_id;
var grown = 1;
while (grown)
{
    grown = 0;
    var gx1 = group_x1;
    var gy1 = group_y1;
    var gx2 = group_x2;
    var gy2 = group_y2;
    var leads = group_leader;
    with (obj_lockbox_wall)
    {
        var wx2 = lock_x + (20 * image_xscale);
        var wy2 = lock_y + (20 * image_yscale);
        if (id != me && second_room_id == my_room && lock_x <= (gx2 + 12) && wx2 >= (gx1 - 12) && lock_y <= (gy2 + 12) && wy2 >= (gy1 - 12))
        {
            if (id < me)
            {
                leads = 0;
            }
            if (lock_x < gx1 || lock_y < gy1 || wx2 > gx2 || wy2 > gy2)
            {
                gx1 = min(gx1, lock_x);
                gy1 = min(gy1, lock_y);
                gx2 = max(gx2, wx2);
                gy2 = max(gy2, wy2);
                grown = 1;
            }
        }
    }
    group_x1 = gx1;
    group_y1 = gy1;
    group_x2 = gx2;
    group_y2 = gy2;
    group_leader = leads;
}
var here = room_get_name(room);
var there = room_get_name(second_room_id);
lock_on_door = 0;
switch (room)
{
    case room_torhouse3:
        lock_on_door = there == "room_asrielroom" || there == "room_torielroom";
        break;
    case room_asghouse3:
        lock_on_door = there == "room_asrielroom_final" || there == "room_asgoreroom";
        break;
    case room_tundra_town:
        lock_on_door = there == "room_tundra_inn" || there == "room_tundra_sanshouse" || there == "room_tundra_library" || there == "room_tundra_grillby" || there == "room_shop1";
        break;
    case room_tundra_sanshouse:
        lock_on_door = there == "room_tundra_paproom" || there == "room_tundra_sansroom";
        break;
    case room_water_blookyard:
        lock_on_door = there == "room_water_blookhouse" || there == "room_water_hapstablook";
        break;
    case room_fire_prelab:
    case room_fire3:
        lock_on_door = there == "room_fire_lab1";
        break;
    case room_fire7:
        lock_on_door = there == "room_fire_turn";
        break;
    case room_fire_walkandbranch2:
        lock_on_door = there == "room_fire_savepoint2";
        break;
    case room_fire_hotelfront_2:
        lock_on_door = there == "room_fire_hotellobby";
        break;
    case room_fire_hotellobby:
        lock_on_door = there == "room_shop4" || there == "room_fire_precore";
        break;
    case room_fire_core1:
        lock_on_door = there == "room_fire_core_premett";
        break;
    case room_fire_core_premett:
        lock_on_door = there == "room_fire_core1";
        break;
}
barrier_style = 0;
if (string_pos("_final", here) > 0 || string_pos("room_asg", here) == 1 || string_pos("room_castle", here) == 1 || here == "room_sanscorridor" || here == "room_lastruins_corridor")
{
    barrier_style = 5;
}
else if (string_pos("room_tor", here) == 1 || here == "room_asrielroom" || here == "room_kitchen" || here == "room_tundra_inn" || here == "room_tundra_grillby" || here == "room_tundra_library" || here == "room_tundra_garage" || here == "room_tundra_paproom" || string_pos("room_tundra_sans", here) == 1 || here == "room_water_blookhouse" || here == "room_water_hapstablook" || here == "room_fire_hotellobby" || here == "room_fire_hoteldoors" || here == "room_fire_hotelbed" || here == "room_fire_restaurant")
{
    barrier_style = 6;
}
else if (string_pos("room_tundra", here) == 1 || here == "room_icecave1" || here == "room_fogroom" || here == "room_dogshrine")
{
    barrier_style = 1;
}
else if (string_pos("room_water", here) == 1)
{
    barrier_style = 2;
}
else if ((string_pos("room_fire_core", here) == 1 && here != "room_fire_coreview2") || string_pos("room_fire_lab", here) == 1 || string_pos("room_truelab", here) == 1)
{
    barrier_style = 4;
}
else if (string_pos("room_fire", here) == 1)
{
    barrier_style = 3;
}
var group_w = group_x2 - group_x1;
var group_h = group_y2 - group_y1;
barrier_side = group_h > group_w || (group_h == group_w && (group_x1 <= 12 || group_x2 >= (room_width - 12)));
if (barrier_side)
{
    barrier_w = 20;
    barrier_h = (max(1, round(group_h / 20)) * 20) + 8;
}
else
{
    barrier_w = max(2, round(group_w / 20)) * 20;
    barrier_h = 28;
}
barrier_x = round(((group_x1 + group_x2) / 2) - (barrier_w / 2));
barrier_y = round(group_y2 - barrier_h);
lock_depth = 50000 - (group_y2 * 10);
if (room == room_water_waterfall3)
{
    lock_depth = -100;
}
if (lock_on_door)
{
    lock_depth -= 60;
    if (room == room_water_blookyard)
    {
        lock_depth = 1;
    }
    padlock_x = round((group_x1 + group_x2) / 2) - 7;
    padlock_y = round((group_y1 + group_y2) / 2) - 13;
    if (group_h == 60)
    {
        padlock_x -= 2;
        padlock_y += 1;
    }
}
else
{
    barrier_x = clamp(barrier_x, 0, max(0, room_width - barrier_w));
    barrier_y = clamp(barrier_y, 0, max(0, room_height - barrier_h));
    padlock_x = (barrier_x + (barrier_w / 2)) - 7;
    padlock_y = (barrier_y + (barrier_h / 2)) - 8;
}
