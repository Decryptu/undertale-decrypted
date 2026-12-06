var _list = ds_list_create();
var _finished = 0;
var _firstFile = file_find_first("*.item", 0);
if (string_length(_firstFile) == 0)
{
    return _list;
}
var found = 0;
for (var i = 0; i < array_length_1d(global.gotcheck); i++)
{
    if (global.gotcheck[i] == _firstFile)
    {
        found = 1;
        i = array_length_1d(global.gotcheck) - 1;
    }
}
if (file_exists(_firstFile) && found == 1)
{
    ds_list_add(_list, _firstFile);
}
while (!_finished)
{
    var _file = file_find_next();
    if (string_length(_file) == 0)
    {
        _finished = 1;
        break;
    }
    else
    {
        var _fullPath = _file;
        found = 0;
        for (var i = 0; i < array_length_1d(global.gotcheck); i++)
        {
            if (global.gotcheck[i] == _fullPath)
            {
                found = 1;
                i = array_length_1d(global.gotcheck) - 1;
            }
        }
        if (file_exists(_fullPath) && found == 1)
        {
            ds_list_add(_list, _fullPath);
        }
        continue;
    }
}
file_find_close();
var file__items = file_text_open_append("items.itsem");
for (var i = 0; i < ds_list_size(_list); i++)
{
    file_file_items = file_text_open_read(ds_list_find_value(_list, i));
    var item_id = file_text_read_string(file_file_items);
    file_text_close(file_file_items);
    file_delete(ds_list_find_value(_list, i));
    file_text_write_string(file__items, ds_list_find_value(_list, i));
    file_text_writeln(file__items);
    file_text_write_string(file__items, item_id);
    file_text_writeln(file__items);
}
file_text_close(file__items);
ds_list_destroy(_list);
