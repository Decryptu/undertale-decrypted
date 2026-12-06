var file = "doorlock.locked";
if (file_exists(file))
{
    var myfileid = file_text_open_read(file);
    var num = 0;
    var str_list = undefined;
    while (!file_text_eof(myfileid))
    {
        str_list[num++] = file_text_read_string(myfileid);
        file_text_readln(myfileid);
    }
    file_text_close(myfileid);
    for (var i = 0; i < array_length_1d(str_list); i++)
    {
        if ((argument0 + " <-> " + argument1) == str_list[i])
        {
            return argument0 + " <-> " + argument1;
        }
        else if ((argument1 + " <-> " + argument0) == str_list[i])
        {
            return argument1 + " <-> " + argument0;
        }
    }
}
return "ERROR: MISSING DOOR ID";
