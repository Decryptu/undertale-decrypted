if (!instance_exists(obj_mainchara) || instance_exists(obj_battlecontroller) || global.interact != 0)
{
    exit;
}
var trap_w = display_get_gui_width();
var trap_h = display_get_gui_height();
if (global.ap_dark_time > 0)
{
    var trap_scale = trap_w / view_wview[0];
    var trap_x = ((obj_mainchara.x + 10) - view_xview[0]) * trap_scale;
    var trap_y = ((obj_mainchara.y + 15) - view_yview[0]) * (trap_h / view_hview[0]);
    var trap_r = 40 * trap_scale;
    draw_set_color(c_black);
    draw_rectangle(-1, -1, trap_w + 1, trap_y - trap_r, false);
    draw_rectangle(-1, trap_y + trap_r, trap_w + 1, trap_h + 1, false);
    draw_rectangle(-1, trap_y - trap_r, trap_x - trap_r, trap_y + trap_r, false);
    draw_rectangle(trap_x + trap_r, trap_y - trap_r, trap_w + 1, trap_y + trap_r, false);
    draw_set_color(c_white);
}
if (global.ap_dog_time > 0)
{
    var dog_scale = (trap_h * 0.6) / sprite_get_height(spr_tobdogl);
    var dog_w = sprite_get_width(spr_tobdogl) * dog_scale;
    var dog_x = trap_w - (((450 - (global.ap_dog_time % 450)) % 150) * ((trap_w + dog_w) / 150));
    draw_sprite_ext(spr_tobdogl, global.ap_dog_time div 5, dog_x + (sprite_get_xoffset(spr_tobdogl) * dog_scale), (trap_h * 0.35) + (sprite_get_yoffset(spr_tobdogl) * dog_scale), dog_scale, dog_scale, 0, c_white, 1);
}
