draw_sprite(spr_apshop_bg, 0, 0, 0);
if (murder == 1)
{
    draw_sprite(spr_tobydogsurprise, 0, 128, 72);
}
else if (surprised > 0)
{
    surprised -= 1;
    draw_sprite(spr_tobydogsurprise, surprised div 4, 128, 72);
}
else
{
    draw_sprite(spr_tobydogeat, current_time div 180, 128, 72);
}
if (instance_exists(OBJ_WRITER))
{
    if (OBJ_WRITER.id != barkwriter || OBJ_WRITER.stringno != barkpage)
    {
        barkwriter = OBJ_WRITER.id;
        barkpage = OBJ_WRITER.stringno;
        if (string_pos("rf", OBJ_WRITER.originalstring) > 0)
        {
            snd_play(snd_pombark);
        }
    }
}
scr_shop_draw_window(menu < 4);
draw_set_color(c_white);
if (menu == 0)
{
    sell = 0;
    selling = 0;
    sidemessage = 0;
    menuc[1] = 0;
    menuc[2] = 0;
    menuc[3] = 0;
    menuc[4] = 0;
    if (instance_exists(OBJ_WRITER) == 0)
    {
        global.msg[0] = "* Arf!&* (The dog is open for&  business.)/*";
        instance_create(0, 110, OBJ_WRITER);
    }
    else if (control_check_pressed(1))
    {
        with (OBJ_WRITER)
        {
            if (halt == 0)
            {
                stringpos = string_length(originalstring);
            }
            control_clear(1);
        }
    }
    menumax = 3;
    var menu_x = scr_shop_divider_pos() + 15;
    var text_x = menu_x + 15;
    draw_text(text_x, 130, scr_gettext("shop_buy"));
    if (slot_count > 0)
    {
        draw_text(text_x, 150, "Loc");
    }
    draw_text(text_x, 170, scr_gettext("shop_talk"));
    draw_text(text_x, 190, scr_gettext("shop_exit"));
    var heart_y = 134;
    if (global.language == "ja")
    {
        heart_y -= 2;
    }
    draw_sprite(spr_heartsmall, 0, menu_x, heart_y + (menuc[0] * 20));
    if (control_check_pressed(0))
    {
        OBJ_WRITER.dfy = 1;
        control_clear(0);
        if (menuc[0] == 0)
        {
            menu = 1;
        }
        if (menuc[0] == 1)
        {
            if (slot_count > 0)
            {
                menu = 1;
                buy_alt = 1;
            }
            else
            {
                OBJ_WRITER.dfy = 0;
                menu = 0;
            }
        }
        if (menuc[0] == 2)
        {
            menu = 3;
        }
        if (menuc[0] == 3)
        {
            sell = 2;
            menu = 4;
        }
    }
}
if (menu == 1 || menu == 2)
{
    if (buy_alt)
    {
        var i = 0 + buy_alt_offset;
        while (i < (4 + buy_alt_offset))
        {
            var cost = "00";
            itemcost[i - buy_alt_offset] = -1;
            if (file_exists(string((i + 1) - 12000) + ".hint"))
            {
                if (file_exists("hub_shop_cost"))
                {
                    thisitm = file_text_open_read("hub_shop_cost");
                    cost = file_text_read_string(thisitm);
                    itemcost[i - buy_alt_offset] = real(cost);
                    file_text_close(thisitm);
                }
                var thisitm = file_text_open_read(string((i + 1) - 12000) + ".hint");
                var itmname = file_text_read_string(thisitm);
                file_text_close(thisitm);
                if (global.bought_shops[i + 20] == 1)
                {
                    itemcost[i - buy_alt_offset] = 0;
                    itmname = "(Bought)";
                    draw_text(30, 130 + (20 * (i - buy_alt_offset)), itmname);
                }
                else
                {
                    draw_text(30, 130 + (20 * (i - buy_alt_offset)), itmname + ": " + string(cost));
                }
            }
            i++;
        }
    }
    else
    {
        itemcost[0] = 20;
        itemcost[1] = 48;
        itemcost[2] = 40;
        itemcost[3] = 54;
        for (var i = 0; i < 4; i++)
        {
            var cost = string(itemcost[i]);
            draw_text(30, 130 + (20 * i), scr_gettext("shop_buy_list", cost, scr_gettext("item_name_" + string(item[i]))));
        }
    }
    if (buy_alt)
    {
        if ((buy_alt_offset + 4) < slot_count)
        {
            draw_sprite(spr_tilearrow, 0, 200, 140);
        }
        if ((buy_alt_offset - 4) >= 0)
        {
            draw_sprite_ext(spr_tilearrow, 0, 175, 140, 1, 1, 180, c_white, 1);
        }
    }
    draw_text(30, 210, scr_gettext("shop_exit_submenu"));
    if (menu == 1)
    {
        menumax = 4;
        if (instance_exists(OBJ_WRITER) == 0)
        {
            if (sidemessage == 0)
            {
                global.msg[0] = "* (Tail&  wagging&  is&  extra.)/*";
            }
            if (sidemessage == 1)
            {
                global.msg[0] = "* Arf!&* (Sold.)/*";
            }
            if (sidemessage == 2)
            {
                global.msg[0] = "* (Sad&  dog&  noise.)/*";
            }
            if (sidemessage == 3)
            {
                global.msg[0] = "* Arf?&* (Not&  enough&  gold.)/*";
            }
            if (sidemessage == 4)
            {
                global.msg[0] = "* (Your&  pockets&  are&  full.)/*";
            }
            instance_create(210, 110, OBJ_WRITER);
        }
        var hearty = 134;
        if (global.language == "ja")
        {
            hearty -= 2;
        }
        draw_sprite(spr_heartsmall, 0, 15, hearty + (menuc[1] * 20));
        if (control_check_pressed(0))
        {
            if (menuc[1] == menumax)
            {
                menu = 0;
                OBJ_WRITER.dfy = 1;
                buy_alt = 0;
            }
            else if (itemcost[menuc[1]] >= 0)
            {
                OBJ_WRITER.dfy = 1;
                menu = 2;
            }
        }
        else if (control_check_pressed(1))
        {
            menu = 0;
            OBJ_WRITER.dfy = 1;
            buy_alt = 0;
        }
        if (buy_alt)
        {
            if (keyboard_check_pressed(vk_right))
            {
                buy_alt_offset += 4;
                if (buy_alt_offset >= slot_count)
                {
                    buy_alt_offset -= 4;
                }
                if (buy_alt_offset < 0)
                {
                    buy_alt_offset = 0;
                }
            }
            else if (keyboard_check_pressed(vk_left))
            {
                buy_alt_offset -= 4;
                if (buy_alt_offset < 0)
                {
                    buy_alt_offset = 0;
                }
            }
        }
        if (menu == 2)
        {
            control_clear(0);
        }
        menuc[2] = 0;
    }
    if (menu == 2)
    {
        var heartx = scr_shop_divider_pos() + 15;
        var textx = heartx + 5;
        if (global.language == "ja")
        {
            textx -= 8;
        }
        menumax = 1;
        draw_text(textx, 130, scr_gettext("shop_buy_prompt1", string(itemcost[menuc[1]])));
        draw_text(textx, 145, scr_gettext("shop_buy_prompt2", string(itemcost[menuc[1]])));
        draw_text(heartx + 15, 170, scr_gettext("yes"));
        draw_text(heartx + 15, 185, scr_gettext("no"));
        var hearty = 174;
        if (global.language == "ja")
        {
            hearty -= 2;
        }
        draw_sprite(spr_heartsmall, 0, heartx, hearty + (menuc[2] * 15));
        if (control_check_pressed(1))
        {
            menu = 1;
            control_clear(1);
            sidemessage = 2;
        }
        else if (control_check_pressed(0))
        {
            control_clear(0);
            if (menuc[2] == 0)
            {
                scr_cost(itemcost[menuc[1]]);
                if (afford == 1)
                {
                    if (buy_alt)
                    {
                        script_execute(scr_checkspot, (menuc[1] + buy_alt_offset + 1) - 12000);
                    }
                    else
                    {
                        script_execute(scr_itemget, item[menuc[1]]);
                    }
                    if (noroom == 0)
                    {
                        if (buy_alt)
                        {
                            global.bought_shops[menuc[1] + buy_alt_offset + 20] = 1;
                        }
                        global.gold -= itemcost[menuc[1]];
                        sidemessage = 1;
                        snd_play(snd_buyitem);
                        surprised = 40;
                    }
                    if (noroom == 1)
                    {
                        sidemessage = 4;
                    }
                }
                else
                {
                    sidemessage = 3;
                }
            }
            if (menuc[2] == 1)
            {
                sidemessage = 2;
            }
            menu = 1;
        }
    }
    if (menuc[1] != 4)
    {
        if (minimenuy > (120 - scr_shop_infobox_height()))
        {
            minimenuy -= 3;
        }
        if (minimenuy > 55)
        {
            minimenuy -= 2;
        }
        if (minimenuy > 80)
        {
            minimenuy -= 4;
        }
        if (minimenuy > 100)
        {
            minimenuy -= 5;
        }
    }
    else if (minimenuy < 120)
    {
        minimenuy += 20;
    }
}
if (menu == 3)
{
    menumax = 4;
    if (global.flag[7] == 0)
    {
        scr_shop_draw_talktitle(0, 0, "Who are you");
        scr_shop_draw_talktitle(1, 0, "Stolen?");
        scr_shop_draw_talktitle(2, 0, "Where are we");
        scr_shop_draw_talktitle(3, 0, "Pet the dog");
    }
    else
    {
        scr_shop_draw_talktitle(0, 0, "Asriel");
        scr_shop_draw_talktitle(1, 0, "Souls");
        scr_shop_draw_talktitle(2, 0, "Escape");
        scr_shop_draw_talktitle(3, 0, "Pet the dog");
    }
    scr_shop_draw_talkmenu();
    if (instance_exists(OBJ_WRITER) == 0)
    {
        global.msg[0] = "* Arf?/*";
        var writerx = 210;
        if (global.language == "ja")
        {
            writerx += 2;
        }
        var writer = instance_create(writerx, 110, OBJ_WRITER);
    }
    if (control_check_pressed(0))
    {
        OBJ_WRITER.dfy = 1;
        if (menuc[3] < menumax)
        {
            sell = menuc[3] + 3;
            control_clear(0);
            menu = 4;
        }
        else
        {
            menu = 0;
        }
    }
    else if (control_check_pressed(1))
    {
        control_clear(1);
        menu = 0;
        OBJ_WRITER.dfy = 1;
    }
}
if (menu < 4)
{
    scr_shop_draw_status();
}
if (menu == 4)
{
    if (sell == 0)
    {
        menu = 0;
    }
    if (instance_exists(OBJ_WRITER) == 0 && selling == 0)
    {
        if (sell == 2)
        {
            global.msg[0] = "* Arf arf!&* (Come back with gold.)/%%";
            if (murder == 1)
            {
                global.msg[0] = "* (The dog watches you leave.)/%%";
            }
        }
        if (sell == 3)
        {
            global.msg[0] = "* Arf!/";
            global.msg[1] = "* (It is a small white dog.)/";
            global.msg[2] = "* (You ask if it owns this shop.)/";
            global.msg[3] = "* Arf./";
            global.msg[4] = "* (That was not a yes.)/%%";
            if (global.flag[7] == 1)
            {
                global.msg[0] = "* (You ask about Asriel.)/";
                global.msg[1] = "* Arf.../";
                global.msg[2] = "* (The dog points its nose at&  the golden flowers outside.)/";
                global.msg[3] = "* (Then it sneezes.)/%%";
            }
        }
        if (sell == 4)
        {
            global.msg[0] = "* (You ask where all these&  things come from.)/";
            global.msg[1] = "* .../";
            global.msg[2] = "* (The dog chews louder.)/";
            global.msg[3] = "* (The bone has PAPYRUS written&  on it.)/";
            global.msg[4] = "* Arf!/%%";
            if (global.flag[7] == 1)
            {
                global.msg[0] = "* (You ask about the souls.)/";
                global.msg[1] = "* (The dog looks away.)/";
                global.msg[2] = "* (It did not eat them.)/";
                global.msg[3] = "* Arf arf./";
                global.msg[4] = "* (It says it checked.)/%%";
            }
        }
        if (sell == 5)
        {
            global.msg[0] = "* (You ask about this place.)/";
            global.msg[1] = "* Arf arf arf!/";
            global.msg[2] = "* (The dog dug it by itself.)/";
            global.msg[3] = "* (It was looking for a bone.)/";
            global.msg[4] = "* (It found a shop.)/%%";
            if (global.flag[7] == 1)
            {
                global.msg[0] = "* (You tell the dog that the&  barrier is gone.)/";
                global.msg[1] = "* Arf!/";
                global.msg[2] = "* (More customers.)/%%";
            }
        }
        if (sell == 6)
        {
            global.msg[0] = "* (You pet the dog.)/";
            global.msg[1] = "* Arf! Arf! Arf!/";
            global.msg[2] = "* (The dog likes you now.)/";
            global.msg[3] = "* (The prices stay the same.)/%%";
            if (global.flag[7] == 1)
            {
                global.msg[0] = "* (You pet the dog, one last&  time.)/";
                global.msg[1] = "* Arf!/";
                global.msg[2] = "* (It is not the last time.)/%%";
            }
        }
        if (sell == 1)
        {
            if (slot_count > 0)
            {
                menu = 1;
                buy_alt = 1;
            }
            else
            {
                menu = 0;
            }
        }
        else
        {
            instance_create(10, 110, OBJ_WRITER);
            selling = 1;
        }
    }
    if (instance_exists(OBJ_WRITER))
    {
        if (control_check_pressed(1) || control_check(2))
        {
            with (OBJ_WRITER)
            {
                if (halt == 0)
                {
                    stringpos = string_length(originalstring);
                }
                control_clear(1);
            }
        }
    }
    if (selling == 1 && instance_exists(OBJ_WRITER) == 0)
    {
        if (sell == 2)
        {
            selling = 2;
            event_user(1);
        }
        else
        {
            if (sell == 1 || sell == 7)
            {
                menu = 0;
            }
            else
            {
                menu = 3;
            }
            sell = 0;
            selling = 0;
        }
    }
}
if (keyboard_check_pressed(vk_down))
{
    menuc[menu] += 1;
    if (menuc[menu] > menumax)
    {
        menuc[menu] = 0;
    }
}
if (keyboard_check_pressed(vk_up))
{
    menuc[menu] -= 1;
    if (menuc[menu] < 0)
    {
        menuc[menu] = menumax;
    }
}
