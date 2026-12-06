switch (argument0)
{
    case 1:
        spell_name = "X-Slash";
        spell_cost = 100;
        req_target = 1;
        spell_desc = "Deals 2 perfectly timed hits against the #opponent.";
        break;
    case 2:
        spell_name = "RedBuster";
        spell_cost = 150;
        req_target = 1;
        spell_desc = "Deals damage to the opponent. #The TDF (True Defense) of the opponent #will be reduced by 10 after being hit.";
        break;
    case 3:
        spell_name = "HopefulHeal";
        spell_cost = 80;
        req_target = 0;
        spell_desc = "Heals 10 HP to yourself. #Heals 2 extra HP per LV.";
        break;
    case 4:
        spell_name = "BraveBash";
        spell_cost = 125;
        req_target = 0;
        spell_desc = "For the next three turns,#you take 75% less damage while moving.";
        break;
    case 5:
        spell_name = "PatientStand";
        spell_cost = 100;
        req_target = 0;
        spell_desc = "For the next two turns,#you heal over time while stationary.";
        break;
    case 6:
        spell_name = "Pacify";
        spell_cost = 187;
        req_target = 1;
        spell_desc = "Spares a target regardless of name color. #Strong foes may ignore.";
        break;
    case 7:
        spell_name = "DefShatter";
        spell_cost = 40;
        req_target = 0;
        spell_desc = "Everyone loses 30 TDF (True Defense) #for the battle, including you.#Will stack if used repeatedly.";
        break;
    case 8:
        spell_name = "RestfulSleep";
        spell_cost = 120;
        req_target = 0;
        spell_desc = "Heals 5 HP to yourself.#Heals 1 extra HP per LV.#This can heal up to double your Max HP.";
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
                spell_name = string_replace_all(spl_name, " ", "");
                spell_cost = spl_tp_cost;
                if (spl_effect_one == "damage_target" || spl_effect_one == "target_defense_reduction" || spl_effect_one == "pacify_target" || spl_effect_two == "damage_target" || spl_effect_two == "target_defense_reduction" || spl_effect_two == "pacify_target")
                {
                    req_target = 1;
                }
                else
                {
                    req_target = 0;
                }
                if (spl_effect_one == "target_defense_reduction")
                {
                    spl_effect_one = "defense_reduction";
                }
                if (spl_effect_one == "damage_target")
                {
                    spl_effect_one = "damage_one";
                }
                if (spl_effect_two == "target_defense_reduction")
                {
                    spl_effect_two = "defense_reduction";
                }
                if (spl_effect_two == "damage_target")
                {
                    spl_effect_two = "damage_one";
                }
                spell_desc = "" + spl_effect_one;
                if (spl_effect_two != "none")
                {
                    spell_desc += (" + " + spl_effect_two);
                }
                spell_desc += "#";
                var counting = 0;
                if (spl_lv_mult > 0)
                {
                    spell_desc += "Scales off LOVE. ";
                    counting += 1;
                }
                if (spl_hp_mult > 0)
                {
                    spell_desc += "Scales off Max HP. ";
                    counting += 1;
                }
                if (spl_atk_mult > 0)
                {
                    if (counting == 2)
                    {
                        spell_desc += "#";
                    }
                    spell_desc += "Scales off ATK. ";
                    counting += 1;
                }
                if (spl_def_mult > 0)
                {
                    if (counting == 2)
                    {
                        spell_desc += "#";
                    }
                    spell_desc += "Scales off DEF. ";
                    counting += 1;
                }
            }
        }
        else
        {
            spell_name = "";
            spell_cost = 0;
            req_target = 0;
            spell_desc = "";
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
char_lim_for_spell_desc = 45;
