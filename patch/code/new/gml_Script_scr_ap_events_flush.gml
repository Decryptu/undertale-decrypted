if (!file_exists("connected"))
{
    exit;
}
if (!file_exists("ap_events.txt"))
{
    var sent_key = ds_map_find_first(global.ap_events);
    while (!is_undefined(sent_key))
    {
        var next_key = ds_map_find_next(global.ap_events, sent_key);
        if (ds_map_find_value(global.ap_events, sent_key) == 1)
        {
            ds_map_delete(global.ap_events, sent_key);
        }
        sent_key = next_key;
    }
}
var event_file = -1;
var event_key = ds_map_find_first(global.ap_events);
while (!is_undefined(event_key))
{
    if (ds_map_find_value(global.ap_events, event_key) == 0)
    {
        if (event_file < 0)
        {
            event_file = file_text_open_append("ap_events.txt");
            if (event_file < 0)
            {
                exit;
            }
        }
        file_text_write_string(event_file, event_key);
        file_text_writeln(event_file);
        ds_map_replace(global.ap_events, event_key, 1);
    }
    event_key = ds_map_find_next(global.ap_events, event_key);
}
if (event_file >= 0)
{
    file_text_close(event_file);
}
