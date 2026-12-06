if (global.frozen_time > 0 && movement > 0)
{
    draw_sprite(spr_heartaqua, image_index, x, y);
}
else
{
    sprite_index = scr_charasetsprite(sprite_index);
    draw_sprite(sprite_index, image_index, x, y);
    sprite_index = pastind;
    scr_orange_scripts_draw();
    scr_cyan_scripts_draw();
}
