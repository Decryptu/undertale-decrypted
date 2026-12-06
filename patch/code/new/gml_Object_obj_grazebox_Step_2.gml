if (instance_exists(obj_heart))
{
    follow_object = 744;
}
offset_center = 0;
if (instance_exists(obj_purpleheart))
{
    offset_center = 1;
    follow_object = 364;
}
if (instance_exists(obj_heart_pl))
{
    follow_object = 448;
}
if (instance_exists(obj_heart_sansbattle))
{
    follow_object = 517;
}
tension_mult = 1;
if (instance_exists(obj_asgoreb))
{
    tension_mult *= 0.1;
}
if (instance_exists(obj_undyne_ex))
{
    tension_mult *= 0.1;
}
if (instance_exists(follow_object))
{
    x = (follow_object.x + 8) - (offset_center * 8);
    y = (follow_object.y + 8) - (offset_center * 8);
}
else
{
    instance_destroy();
}
