players = scr_findallplayers();
for (var i = 0; i < ds_list_size(players); i++)
{
    if (file_exists(ds_list_find_value(players, i)))
    {
        thisfile = file_text_open_read(ds_list_find_value(players, i));
        xx = file_text_read_string(thisfile);
        file_text_readln(thisfile);
        yy = file_text_read_string(thisfile);
        file_text_readln(thisfile);
        rm = file_text_read_string(thisfile);
        file_text_readln(thisfile);
        spr = file_text_read_string(thisfile);
        file_text_readln(thisfile);
        frm = file_text_read_string(thisfile);
        file_text_readln(thisfile);
        var failedtofind = 1;
        for (var j = 1; j < array_length_1d(global.sprites); j++)
        {
            if (global.sprites[j] == spr)
            {
                spr = global.spritesId[j];
                failedtofind = 0;
            }
        }
        if (failedtofind && sprite_exists(spr))
        {
            spr = asset_get_index(spr);
        }
        if (round(real(frm)) >= sprite_get_number(spr) && round(real(frm)) < 0)
        {
            frm = 0;
        }
        if (rm == room_get_name(room))
        {
            if (sprite_exists(spr))
            {
                draw_sprite(spr, round(real(frm)), real(xx), real(yy));
            }
        }
        file_text_close(thisfile);
    }
}
ds_list_destroy(players);
