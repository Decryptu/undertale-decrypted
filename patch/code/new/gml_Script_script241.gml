var fl = file_text_open_read("Custom Sprites/which_character.txt");
file_text_readln(fl);
var char = file_text_read_string(fl);
file_text_close(fl);
pastind = argument0;
for (var i = 1; i < array_length_1d(global.sprites); i++)
{
    if (global.sprites[i] == (sprite_get_name(argument0) + "_" + char))
    {
        pastind = argument0;
        return global.spritesId[i];
    }
}
return argument0;
