if (global.cyan_spell_active >= 1)
{
    var cyan_sprite = scr_charasetsprite(2598);
    if (movement > 0 && global.mnfight == 2)
    {
        draw_sprite_ext(cyan_sprite, 0, x + 16, y + 16, image_xscale, image_yscale, 180, c_white, global.cyan_spell_timer / 30);
    }
    else
    {
        draw_sprite_ext(cyan_sprite, 0, x + 16, y + 16, image_xscale, image_yscale, 180, c_white, 0.5);
    }
}
