if (group_leader && x > -999)
{
    if (!lock_on_door)
    {
        var style = barrier_style;
        if (style == 4 && (current_time % 400) < 200)
        {
            style = 7;
        }
        if (barrier_side)
        {
            draw_sprite_part(spr_ap_barrier, style, 40, 0, 20, 14, barrier_x, barrier_y);
            for (var i = 14; i < (barrier_h - 14); i += 20)
            {
                draw_sprite_part(spr_ap_barrier, style, 40, 14, 20, 20, barrier_x, barrier_y + i);
            }
            draw_sprite_part(spr_ap_barrier, style, 40, 34, 20, 14, barrier_x, (barrier_y + barrier_h) - 14);
            for (var i = 0; i < barrier_h; i += 10)
            {
                draw_sprite_part(spr_ap_chain, 1, 0, 0, 10, min(10, barrier_h - i), barrier_x + 5, barrier_y + i);
            }
        }
        else
        {
            draw_sprite_part(spr_ap_barrier, style, 0, 0, 10, 28, barrier_x, barrier_y);
            for (var i = 10; i < (barrier_w - 10); i += 20)
            {
                draw_sprite_part(spr_ap_barrier, style, 10, 0, 20, 28, barrier_x + i, barrier_y);
            }
            draw_sprite_part(spr_ap_barrier, style, 30, 0, 10, 28, (barrier_x + barrier_w) - 10, barrier_y);
            for (var i = 0; i < barrier_w; i += 10)
            {
                draw_sprite(spr_ap_chain, 0, barrier_x + i, barrier_y + 11);
            }
        }
    }
    if (room == room_tundra_sanshouse && lock_on_door)
    {
        draw_sprite((second_room_id == 77) ? spr_papdoor : spr_sansdoor, 0, group_x1, group_y1);
    }
    draw_sprite(spr_ap_lock, 0, padlock_x, padlock_y);
}
