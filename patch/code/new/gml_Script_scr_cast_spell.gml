switch (argument0)
{
    case 1:
        spell_name = "X-Slash";
        mons = global.monsterinstance[global.mytarget];
        script_execute(scr_attackcalc);
        global.damage = damage;
        global.damage += random(2);
        global.damage = round(global.damage * 2.2);
        global.damage = round(global.damage * 2);
        global.hurtanim[global.mytarget] = 1;
        global.damagetimer = 1;
        global.myfight = 1;
        snd_play(snd_punchstrong);
        with (mons)
        {
            takedamage = global.damage;
        }
        break;
    case 2:
        spell_name = "RedBuster";
        mons = global.monsterinstance[global.mytarget];
        script_execute(scr_attackcalc);
        if (global.monsterdef[global.mytarget] < 900)
        {
            global.monsterdef[global.mytarget] -= 10;
        }
        global.damage = damage;
        global.damage += random(2);
        global.damage = round(global.damage * 2.2);
        global.hurtanim[global.mytarget] = 1;
        global.damagetimer = 1;
        global.myfight = 1;
        with (mons)
        {
            takedamage = global.damage;
        }
        break;
    case 3:
        spell_name = "HopefulHeal";
        scr_recover(8 + (global.lv * 2));
        snd_play(snd_power);
        alarm[5] = 3;
        break;
    case 4:
        spell_name = "BraveBash";
        global.orange_spell_active = 3;
        snd_play(snd_tearcard);
        alarm[5] = 3;
        break;
    case 5:
        spell_name = "PatientStand";
        global.cyan_spell_active = 2;
        snd_play(snd_save);
        alarm[5] = 3;
        break;
    case 6:
        spell_name = "Pacify";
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
            global.damage = 0;
            global.hurtanim[global.mytarget] = 1;
            global.damagetimer = 1;
            global.myfight = 1;
            with (mons)
            {
                takedamage = global.damage;
            }
        }
        else
        {
            alarm[5] = 3;
        }
        break;
    case 7:
        spell_name = "DefShatter";
        if (global.monster[0] == 1)
        {
            global.monsterdef[0] -= 30;
        }
        if (global.monster[1] == 1)
        {
            global.monsterdef[1] -= 30;
        }
        if (global.monster[2] == 1)
        {
            global.monsterdef[2] -= 30;
        }
        global.df -= 30;
        alarm[5] = 3;
        snd_play(snd_heavydamage);
        break;
    case 8:
        spell_name = "RestfulSleep";
        maxedout = 0;
        if (global.hp < (global.maxhp * 2))
        {
            global.hp += (4 + global.lv);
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
        snd_play(snd_save);
        alarm[5] = 3;
        break;
    default:
        if (argument0 >= 1000 && argument0 < 1100)
        {
            if (file_exists("proc_spell_data.spell"))
            {
                spl_fl = file_text_open_read("proc_spell_data.spell");
                for (var linenumb = 0; !file_text_eof(spl_fl); linenumb += 1)
                {
                    if ((linenumb + 1) == (argument0 - 1000))
                    {
                        spl_name = file_text_read_string(spl_fl);
                        file_text_readln(spl_fl);
                        spl_effect_one = file_text_read_string(spl_fl);
                        file_text_readln(spl_fl);
                        spl_effect_two = file_text_read_string(spl_fl);
                        file_text_readln(spl_fl);
                        spl_soul_length = real(file_text_read_string(spl_fl));
                        file_text_readln(spl_fl);
                        spl_tp_cost = real(file_text_read_string(spl_fl));
                        file_text_readln(spl_fl);
                        spl_lv_add = real(file_text_read_string(spl_fl));
                        file_text_readln(spl_fl);
                        spl_lv_sub = real(file_text_read_string(spl_fl));
                        file_text_readln(spl_fl);
                        spl_lv_mult = real(file_text_read_string(spl_fl));
                        file_text_readln(spl_fl);
                        spl_lv_div = real(file_text_read_string(spl_fl));
                        file_text_readln(spl_fl);
                        spl_hp_add = real(file_text_read_string(spl_fl));
                        file_text_readln(spl_fl);
                        spl_hp_sub = real(file_text_read_string(spl_fl));
                        file_text_readln(spl_fl);
                        spl_hp_mult = real(file_text_read_string(spl_fl));
                        file_text_readln(spl_fl);
                        spl_hp_div = real(file_text_read_string(spl_fl));
                        file_text_readln(spl_fl);
                        spl_atk_add = real(file_text_read_string(spl_fl));
                        file_text_readln(spl_fl);
                        spl_atk_sub = real(file_text_read_string(spl_fl));
                        file_text_readln(spl_fl);
                        spl_atk_mult = real(file_text_read_string(spl_fl));
                        file_text_readln(spl_fl);
                        spl_atk_div = real(file_text_read_string(spl_fl));
                        file_text_readln(spl_fl);
                        spl_def_add = real(file_text_read_string(spl_fl));
                        file_text_readln(spl_fl);
                        spl_def_sub = real(file_text_read_string(spl_fl));
                        file_text_readln(spl_fl);
                        spl_def_mult = real(file_text_read_string(spl_fl));
                        file_text_readln(spl_fl);
                        spl_def_div = real(file_text_read_string(spl_fl));
                        file_text_readln(spl_fl);
                        spl_target_def_add = real(file_text_read_string(spl_fl));
                        file_text_readln(spl_fl);
                        spl_target_def_sub = real(file_text_read_string(spl_fl));
                        file_text_readln(spl_fl);
                        spl_target_def_mult = real(file_text_read_string(spl_fl));
                        file_text_readln(spl_fl);
                        spl_target_def_div = real(file_text_read_string(spl_fl));
                        file_text_readln(spl_fl);
                        spl_total_add = real(file_text_read_string(spl_fl));
                        file_text_readln(spl_fl);
                        spl_total_sub = real(file_text_read_string(spl_fl));
                        file_text_readln(spl_fl);
                        spl_total_mult = real(file_text_read_string(spl_fl));
                        file_text_readln(spl_fl);
                        spl_total_div = real(file_text_read_string(spl_fl));
                        file_text_readln(spl_fl);
                    }
                    else
                    {
                        file_text_readln(spl_fl);
                        file_text_readln(spl_fl);
                        file_text_readln(spl_fl);
                        file_text_readln(spl_fl);
                        file_text_readln(spl_fl);
                        file_text_readln(spl_fl);
                        file_text_readln(spl_fl);
                        file_text_readln(spl_fl);
                        file_text_readln(spl_fl);
                        file_text_readln(spl_fl);
                        file_text_readln(spl_fl);
                        file_text_readln(spl_fl);
                        file_text_readln(spl_fl);
                        file_text_readln(spl_fl);
                        file_text_readln(spl_fl);
                        file_text_readln(spl_fl);
                        file_text_readln(spl_fl);
                        file_text_readln(spl_fl);
                        file_text_readln(spl_fl);
                        file_text_readln(spl_fl);
                        file_text_readln(spl_fl);
                        file_text_readln(spl_fl);
                        file_text_readln(spl_fl);
                        file_text_readln(spl_fl);
                        file_text_readln(spl_fl);
                        file_text_readln(spl_fl);
                        file_text_readln(spl_fl);
                        file_text_readln(spl_fl);
                        file_text_readln(spl_fl);
                    }
                }
                file_text_close(spl_fl);
                spell_name = spl_name;
                var effect_value = 0;
                effect_value += (((global.lv + spl_lv_add) - spl_lv_sub) * (spl_lv_mult / spl_lv_div));
                effect_value += (((global.maxhp + spl_hp_add) - spl_hp_sub) * (spl_hp_mult / spl_hp_div));
                effect_value += (((global.at + spl_atk_add) - spl_atk_sub) * (spl_atk_mult / spl_atk_div));
                effect_value += (((global.df + spl_def_add) - spl_def_sub) * (spl_def_mult / spl_def_div));
                effect_value = max(1, floor(((effect_value + spl_total_add) - spl_total_sub) * (spl_total_mult / spl_total_div)));
                show_message(effect_value);
                damaged_monster = 0;
                if (spl_effect_one == spl_effect_two && spl_effect_one == "damage_all")
                {
                    scr_cast_custom_spell(spl_effect_one, effect_value, 1, 1);
                    scr_cast_custom_spell(spl_effect_two, max(1, floor(effect_value / 2)), 0, 2);
                }
                else
                {
                    scr_cast_custom_spell(spl_effect_one, effect_value, 0, 1);
                    scr_cast_custom_spell(spl_effect_two, max(1, floor(effect_value / 2)), 0, 2);
                }
                if (!damaged_monster)
                {
                    alarm[5] = 3;
                }
            }
        }
        else
        {
            spell_name = "";
            alarm[5] = 3;
        }
        break;
}
if (file_exists("Custom Sprites/which_character.txt"))
{
    fl = file_text_open_read("Custom Sprites/which_character.txt");
    file_text_readln(fl);
    char = file_text_read_string(fl);
    file_text_close(fl);
    if (file_exists("Custom Sprites/" + char + "/spell_names.txt"))
    {
        fl = file_text_open_read("Custom Sprites/" + char + "/spell_names.txt");
        for (var linenumb = 0; !file_text_eof(fl); linenumb += 1)
        {
            var cur_spel_line = file_text_read_string(fl);
            file_text_readln(fl);
            var splits = string_split(cur_spel_line, "=");
            if (splits[0] == spell_name)
            {
                spell_name = splits[1];
                break;
            }
        }
        file_text_close(fl);
    }
}
