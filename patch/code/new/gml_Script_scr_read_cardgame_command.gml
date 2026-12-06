fl = file_text_open_read("game" + string(argument0) + "player" + string(argument1) + ".minigame");
return_args = undefined;
return_args[0] = "ERROR";
file_text_readln(fl);
file_text_readln(fl);
return_args[0] = file_text_read_string(fl);
file_text_readln(fl);
if (return_args[0] == "played a card")
{
    return_args[1] = file_text_read_string(fl);
    file_text_writeln(fl);
}
if (return_args[0] == "joined")
{
}
file_text_close(fl);
