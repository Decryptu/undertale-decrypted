fl = file_text_open_append("remove.gift");
file_text_write_string(fl, string(argument0) + "]:::[" + argument1);
file_text_writeln(fl);
file_text_close(fl);
noroom = 0;
