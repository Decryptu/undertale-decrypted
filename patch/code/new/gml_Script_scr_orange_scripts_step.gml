if (global.orange_spell_active >= 1)
{
    if (!instance_exists(obj_purpleheart) || object_index == obj_purpleheart)
    {
        if (x_pre != x || y_pre != y)
        {
            global.orange_active = 1;
        }
        else
        {
            global.orange_active = 0;
        }
    }
}
