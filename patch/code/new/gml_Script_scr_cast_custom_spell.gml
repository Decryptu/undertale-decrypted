if (argument0 == "heal")
{
    scr_recover(argument1);
    snd_play(snd_power);
}
if (argument0 == "over_heal")
{
    maxedout = 0;
    if (global.hp < (global.maxhp * 2))
    {
        global.hp += argument1;
    }
    else
    {
        maxedout = 1;
    }
    if (global.hp >= (global.maxhp * 2) && maxedout == 0)
    {
        global.hp = global.maxhp * 2;
        maxedout = 1;
    }
    snd_play(snd_power);
}
if (argument0 == "damage_target")
{
    if (global.monster[global.mytarget] == 1)
    {
        damaged_monster = 1;
        mons = global.monsterinstance[global.mytarget];
        damage = max(1, floor(argument1 - (((global.monsterdef[global.mytarget] + spl_target_def_add) - spl_target_def_sub) * (spl_target_def_mult / spl_target_def_div))));
        global.damage = damage;
        global.hurtanim[global.mytarget] = 1;
        global.damagetimer = 1;
        global.myfight = 1;
        with (mons)
        {
            takedamage += global.damage;
        }
    }
}
if (argument0 == "damage_all")
{
    last_target = global.mytarget;
    damaged_monster = 1;
    if (global.monster[0] != 0)
    {
        mons = global.monsterinstance[0];
        global.mytarget = 0;
        damage = max(1, floor(argument1 - (((global.monsterdef[0] + spl_target_def_add) - spl_target_def_sub) * (spl_target_def_mult / spl_target_def_div))));
        global.damage = damage;
        global.hurtanim[0] = 1;
        global.damagetimer = 1;
        global.myfight = 1;
        with (mons)
        {
            global.mytarget = 0;
            takedamage += global.damage;
            if (argument2 == 0)
            {
                temp_obj_write = instance_create((x + (sprite_width / 2)) - 48, y - 24, obj_dmgwriter);
                global.damage = takedamage;
                with (temp_obj_write)
                {
                    dmg = global.damage;
                    alarm[2] = 30;
                }
            }
            global.mytarget = -1;
        }
    }
    if (global.monster[1] != 0)
    {
        mons = global.monsterinstance[1];
        global.mytarget = 1;
        damage = max(1, floor(argument1 - (((global.monsterdef[1] + spl_target_def_add) - spl_target_def_sub) * (spl_target_def_mult / spl_target_def_div))));
        global.damage = damage;
        global.hurtanim[1] = 1;
        global.damagetimer = 1;
        global.myfight = 1;
        with (mons)
        {
            global.mytarget = 1;
            takedamage += global.damage;
            if (argument2 == 0)
            {
                temp_obj_write = instance_create((x + (sprite_width / 2)) - 48, y - 24, obj_dmgwriter);
                global.damage = takedamage;
                with (temp_obj_write)
                {
                    dmg = global.damage;
                    alarm[2] = 30;
                }
            }
            global.mytarget = -1;
        }
    }
    if (global.monster[2] != 0)
    {
        mons = global.monsterinstance[2];
        damage = max(1, floor(argument1 - (((global.monsterdef[2] + spl_target_def_add) - spl_target_def_sub) * (spl_target_def_mult / spl_target_def_div))));
        global.damage = damage;
        global.hurtanim[2] = 1;
        global.damagetimer = 1;
        global.myfight = 1;
        with (mons)
        {
            global.mytarget = 2;
            takedamage += global.damage;
            if (argument2 == 0)
            {
                temp_obj_write = instance_create((x + (sprite_width / 2)) - 48, y - 24, obj_dmgwriter);
                global.damage = takedamage;
                with (temp_obj_write)
                {
                    dmg = global.damage;
                    alarm[2] = 30;
                }
            }
            global.mytarget = -1;
        }
    }
    global.mytarget = last_target;
}
if (argument0 == "target_defense_reduction")
{
    if (global.monster[global.mytarget] == 1)
    {
        global.monsterdef[global.mytarget] -= argument1;
    }
}
if (argument0 == "brave_defense")
{
    global.orange_spell_active = spl_soul_length / argument3;
}
if (argument0 == "patient_regen")
{
    global.cyan_spell_active = spl_soul_length / argument3;
}
if (argument0 == "pacify_target")
{
    if (global.monster[global.mytarget] == 1)
    {
        mons = global.monsterinstance[global.mytarget];
        if (scr_can_pacify())
        {
            mons.killed = 0;
            instance_destroy(mons);
            snd_play(snd_saber3);
        }
        else if (global.monstertype[global.mytarget] != 68)
        {
            snd_play(snd_saber3);
            snd_play(snd_breaka);
        }
        if (global.monstertype[global.mytarget] == 68)
        {
            damaged_monster = 1;
            global.damage = 0;
            global.hurtanim[global.mytarget] = 1;
            global.damagetimer = 1;
            global.myfight = 1;
            with (mons)
            {
                takedamage = global.damage;
            }
        }
    }
}
if (argument0 == "self_defense_reduction")
{
    global.df -= argument1;
}
