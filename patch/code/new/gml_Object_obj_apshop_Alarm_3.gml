if (global.flag[7] == 0)
{
    caster_free(shopmus);
}
instance_create(0, 0, obj_persistentfader);
global.entrance = 23;
room_goto(room_area1);
