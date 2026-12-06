fl = file_text_open_write("myself.minigame");
file_text_write_string(fl, string(gameid));
file_text_writeln(fl);
file_text_write_string(fl, string(playerid));
file_text_writeln(fl);
if (argument0 == "play")
{
    file_text_write_string(fl, "played a card");
    file_text_writeln(fl);
    file_text_write_string(fl, string(argument1));
    file_text_writeln(fl);
}
if (argument0 == "join")
{
    file_text_write_string(fl, "joined");
    file_text_writeln(fl);
}
file_text_close(fl);
