buffer += 1;
global.interact = 1;
if (buffer > 3)
{
    xx = view_xview[view_current];
    yy = view_yview[view_current] + 6;
    var boxofs = 8;
    var heartofs = 9;
    var itemofs = 23;
    if (global.language == "ja")
    {
        boxofs = 6;
        heartofs = 7;
        itemofs = 19;
    }
    draw_set_color(c_white);
    ossafe_fill_rectangle(xx + boxofs, yy + (boxofs - 6), xx + (320 - boxofs), yy + (234 - boxofs));
    draw_set_color(c_black);
    ossafe_fill_rectangle(xx + (boxofs + 3), yy + (boxofs - 3), xx + (317 - boxofs), yy + (231 - boxofs));
    scr_setfont(fnt_maintext);
    draw_set_color(c_white);
    scr_itemname();
    for (i = 0; i < 8; i += 1)
    {
        draw_set_color(c_white);
        draw_text(xx + boxofs + 3 + itemofs, yy + 30 + (i * 16), global.itemname[i]);
        if (global.item[i] == 0)
        {
            draw_set_color(c_red);
            draw_line(xx + boxofs + 3 + itemofs + 5, yy + 40 + (i * 16), xx + boxofs + 3 + itemofs + 95, yy + 40 + (i * 16));
        }
    }
    draw_set_color(c_white);
    scr_drawtext_centered(xx + boxofs + 3 + itemofs + 50, yy + 9, scr_gettext("itembox_title_inventory"));
    scr_drawtext_centered(xx + 162 + itemofs + 50, yy + 9, "Endless");
    for (i = 0; i < 10; i += 1)
    {
        if ((i + ap_offset) < global.team_players_length)
        {
            draw_set_color(c_white);
            draw_text(xx + 162 + itemofs, yy + 30 + (i * 16), global.team_players[ap_offset + i]);
            if (global.team_players[ap_offset + i] == "")
            {
                draw_set_color(c_red);
                draw_line(xx + 162 + itemofs + 5, yy + 40 + (i * 16), xx + 162 + itemofs + 95, yy + 40 + (i * 16));
            }
        }
        else
        {
            draw_set_color(c_red);
            draw_line(xx + 162 + itemofs + 5, yy + 40 + (i * 16), xx + 162 + itemofs + 95, yy + 40 + (i * 16));
        }
    }
    draw_set_color(c_white);
    if (ap_offset > 0)
    {
        draw_sprite_ext(spr_tilearrow, 0, xx + 162 + itemofs + 116, yy + 40, 1, 1, 90, c_white, 1);
    }
    if ((ap_offset + 10) < global.team_players_length)
    {
        draw_sprite_ext(spr_tilearrow, 0, xx + 162 + itemofs + 116, yy + 40 + 144, 1, 1, -90, c_white, 1);
    }
    draw_set_color(c_white);
    draw_line(xx + 160, yy + 40, xx + 160, yy + 190);
    draw_line(xx + 161, yy + 40, xx + 161, yy + 190);
    scr_drawtext_icons(xx + 100, yy + 192, scr_gettext("itembox_close"));
    scr_drawtext_icons(xx + 30, yy + 197 + 7, "Hold \*C and press [UP] or [DOWN] to scroll");
    if (control_check(2))
    {
        if (keyboard_check_pressed(vk_up))
        {
            if (ap_offset > 0)
            {
                ap_offset -= 10;
            }
            if (ap_offset < 0)
            {
                ap_offset = 0;
            }
        }
        if (keyboard_check_pressed(vk_down))
        {
            if ((ap_offset + 10) < global.team_players_length)
            {
                ap_offset += 10;
            }
            if ((ap_offset + 10) > global.team_players_length)
            {
                ap_offset = global.team_players_length - 10;
            }
        }
    }
    else
    {
        if (keyboard_check_pressed(vk_up))
        {
            if (column == 0 && c0y > 0)
            {
                c0y -= 1;
            }
            if (column == 1)
            {
                if (c1y > 0)
                {
                    c1y -= 1;
                }
                else if (ap_offset > 0)
                {
                    ap_offset -= 1;
                }
            }
        }
        if (keyboard_check_pressed(vk_down))
        {
            if (column == 0 && c0y < 7)
            {
                c0y += 1;
            }
            if (column == 1)
            {
                if (c1y < 9)
                {
                    c1y += 1;
                }
                else if ((ap_offset + c1y + 1) < global.team_players_length)
                {
                    ap_offset += 1;
                }
            }
        }
    }
    draw_sprite(spr_heartsmall, 0, xx + boxofs + 3 + heartofs, yy + 35 + (16 * c0y));
    if (column == 1)
    {
        draw_sprite(spr_heartsmall, 0, xx + 162 + heartofs, yy + 35 + (16 * c1y));
    }
    if (control_check_pressed(0) && buffer > 6)
    {
        if (column == 1)
        {
            if (global.team_players_length > (c1y + ap_offset))
            {
                script_execute(scr_giftitem, global.item[c0y], global.team_players[c1y + ap_offset]);
                if (noroom == 0)
                {
                    script_execute(scr_itemshift, c0y, 0);
                    scr_save();
                }
            }
            column = 0;
        }
        else if (column == 0)
        {
            scr_checkifgift(global.item[c0y]);
            if (valid_item == 1)
            {
                column = 1;
            }
        }
    }
    if (control_check_pressed(1))
    {
        global.interact = 0;
        if (spec == 1)
        {
            global.menuno = 0;
        }
        obj_overworldcontroller.buffer = -2;
        instance_destroy();
        exit;
    }
}
