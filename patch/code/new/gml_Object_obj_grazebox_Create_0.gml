if (instance_exists(obj_heart))
{
    follow_object = 744;
}
offset_center = 0;
if (instance_exists(obj_purpleheart))
{
    follow_object = 364;
    offset_center = 1;
}
if (instance_exists(obj_heart_pl))
{
    follow_object = 448;
}
if (instance_exists(obj_heart_sansbattle))
{
    follow_object = 517;
}
x = follow_object.x + 10;
y = follow_object.y + 10;
global.grazecount = 5;
global.second_grazecount = 50;
if (global.custom_savedata[9] == 0)
{
    instance_destroy(-1);
}
grazetimer = 0;
tension_mult = 1;
if (instance_exists(obj_asgoreb))
{
    tension_mult *= 0.1;
}
if (instance_exists(obj_undyne_ex))
{
    tension_mult *= 0.1;
}
