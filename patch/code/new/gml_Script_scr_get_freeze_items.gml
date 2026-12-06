if (file_exists("items.itsem"))
{
    num = 0;
    str = undefined;
    file_all = file_text_open_read("items.itsem");
    loc_names = undefined;
    loc_names[0] = "";
    item_names = undefined;
    item_names[0] = "";
    for (ieee = 0; !file_text_eof(file_all); ieee += 1)
    {
        loc_names[ieee] = file_text_read_string(file_all);
        file_text_readln(file_all);
        item_names[ieee] = file_text_read_string(file_all);
        file_text_readln(file_all);
    }
    file_text_close(file_all);
    for (var iei = 0; iei < array_length_1d(loc_names); iei++)
    {
        trueitm = real(string_digits(item_names[iei]));
        if (trueitm == 77091)
        {
            loc_name = loc_names[iei];
            var found = 0;
            for (var i = 0; i < array_length_1d(global.gotcheck); i++)
            {
                if (global.gotcheck[i] == loc_name)
                {
                    found = 1;
                    i = array_length_1d(global.gotcheck) - 1;
                }
            }
            if (found == 0)
            {
                if (global.frozen_time < 0)
                {
                    global.frozen_time = 0;
                }
                global.frozen_time += global.freeze_length;
                for (var i = 0; i < array_length_1d(global.gotcheck); i++)
                {
                    if (global.gotcheck[i] == "-1")
                    {
                        global.gotcheck[i] = loc_name;
                        i = array_length_1d(global.gotcheck) + 999;
                    }
                }
            }
        }
    }
}
