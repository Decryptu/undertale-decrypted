var _list = ds_list_create();
var _finished = 0;
var _file = file_find_first("*.playerspot", 0);
while (_file != "")
{
    ds_list_add(_list, _file);
    _file = file_find_next();
}
file_find_close();
return _list;
