var neut_area = argument0;
if (neut_area < 4)
{
    scr_ap_route_shared(neut_area);
}
if (neut_area == 0)
{
    scr_ap_route_option("Napstablook", global.custom_savedata[911] == 1, "Blocks the hall. Cheer him up,#or talk him into leaving.");
    scr_ap_route_option("Toriel", scr_ap_route_checked(66) || global.flag[45] >= 4, "In her basement. Fight or spare#her for a check.");
}
if (neut_area == 1)
{
    scr_ap_route_option("Doggo", global.custom_savedata[912] == 1, "In the first guard post, in the#woods.");
    scr_ap_route_option("Dogi", global.custom_savedata[913] == 1, "Dogamy and Dogaressa, past the#plate of spaghetti.");
    scr_ap_route_option("Greater Dog", global.custom_savedata[914] == 1, "In the snow piles before the#long bridge.");
    scr_ap_route_option("Papyrus", scr_ap_route_checked(67) || global.flag[67] == 1 || global.flag[88] > 0, "In the fog after the town.#Beating him is a check.");
}
if (neut_area == 2)
{
    scr_ap_route_option("Shyren", global.custom_savedata[915] == 1, "In the dark hall by the statue#room.");
    scr_ap_route_option("Mad Dummy", global.custom_savedata[916] == 1, "Garbage Dump. Dodge so that its#own magic hits it.");
    scr_ap_route_option("Undyne", scr_ap_route_checked(68) || global.flag[354] == 2 || global.flag[350] == 1, "Beating her or reaching Hotland#is a check.");
}
if (neut_area == 3)
{
    scr_ap_route_option("Royal Guards", global.custom_savedata[917] == 1, "On the way up, before the#spiders.");
    scr_ap_route_option("Muffet", global.custom_savedata[918] == 1, "In the spider parlor.");
}
if (neut_area == 4)
{
    scr_ap_route_option("Mettaton", scr_ap_route_checked(62) || global.flag[425] == 1 || global.flag[492] == 1 || global.flag[493] >= 8, "End of the CORE. Turn him#around, then beat him for a#check.");
}
if (neut_area == 5)
{
    scr_ap_route_keys();
    scr_ap_route_need("Asgore", 0, "Bring your best gear and food.#Talk 3 times to weaken him,#then FIGHT.");
    scr_ap_route_need("Flowey", 0, "Right after Asgore. ACT when#the souls call, then FIGHT.");
}
