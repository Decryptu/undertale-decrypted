if (global.custom_savedata[900] > 0)
{
    return global.custom_savedata[900];
}
if (global.rt == -1)
{
    return 3;
}
if (global.rt == 1)
{
    return 2;
}
return 1;
