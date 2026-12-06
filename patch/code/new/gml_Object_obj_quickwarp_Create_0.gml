myinteract = 0;
image_xscale = 1;
image_yscale = 1;
image_speed = 0.2;
instance_destroy(-1);
exit;
var rr = 0;
for (rr = 0; rr < 999; rr += 1)
{
    found_myself = 0;
    my_warp_name = "ERROR";
    if (rr == 4)
    {
        my_warp_name = "Hub";
    }
    if (rr == 12)
    {
        my_warp_name = "Ruins Encounter Room";
    }
    for (var i = 0; i < 99; i += 1)
    {
        if (global.warp_savedata[i] == rr)
        {
            found_myself = 1;
        }
    }
    if (found_myself == 0 && my_warp_name != "ERROR")
    {
        for (var i = 0; i < 99; i += 1)
        {
            if (global.warp_savedata[i] == -1)
            {
                global.warp_savedata[i] = rr;
                global.warp_name_savedata[i] = my_warp_name;
                i = 999;
            }
        }
    }
}
rr = room;
found_myself = 0;
my_warp_name = "ERROR";
if (rr == 4)
{
    my_warp_name = "Hub";
}
if (rr == 12)
{
    my_warp_name = "Ruins Encounter Room";
}
for (var i = 0; i < 99; i += 1)
{
    if (global.warp_savedata[i] == rr)
    {
        found_myself = 1;
    }
}
if (found_myself == 0)
{
    for (var i = 0; i < 99; i += 1)
    {
        if (global.warp_savedata[i] == -1)
        {
            global.warp_savedata[i] = rr;
            global.warp_name_savedata[i] = my_warp_name;
            i = 999;
        }
    }
}
