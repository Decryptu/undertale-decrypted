if (!instance_exists(obj_purpleheart) || object_index == obj_purpleheart)
{
    if (global.cyan_spell_active >= 1 && movement > 0)
    {
        if (x_pre == x && y_pre == y && global.invc <= 0 && global.mnfight == 2)
        {
            global.cyan_spell_timer += 1;
        }
        else
        {
            global.cyan_spell_timer = 0;
        }
    }
    if (global.cyan_spell_timer >= 30)
    {
        maxedout = 0;
        if (global.hp < global.maxhp)
        {
            global.hp += ceil(global.maxhp / 20);
        }
        else
        {
            maxedout = 1;
        }
        global.cyan_spell_timer -= 10;
        if (global.hp >= global.maxhp && maxedout == 0)
        {
            global.hp = global.maxhp;
            maxedout = 1;
        }
    }
}
