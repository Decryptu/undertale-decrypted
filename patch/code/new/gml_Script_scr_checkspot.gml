noroom = 0;
file = file_text_open_append("check.spot");
file_text_write_string(file, string(argument0));
file_text_writeln(file);
file_text_close(file);
