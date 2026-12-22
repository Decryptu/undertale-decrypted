if (!variable_global_exists("ap_music"))
{
    return argument0;
}
if (ds_map_size(global.ap_music) == 0 && file_exists("ap_music.map"))
{
    var music_file = file_text_open_read("ap_music.map");
    while (!file_text_eof(music_file))
    {
        var song_name = file_text_read_string(music_file);
        file_text_readln(music_file);
        var song_replacement = file_text_read_string(music_file);
        file_text_readln(music_file);
        if (song_name != "" && song_replacement != "")
        {
            ds_map_add(global.ap_music, song_name, song_replacement);
        }
    }
    file_text_close(music_file);
}
if (ds_map_exists(global.ap_music, argument0))
{
    return ds_map_find_value(global.ap_music, argument0);
}
return argument0;
