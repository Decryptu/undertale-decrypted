var geno_area = argument0;
if (geno_area == 0)
{
    scr_ap_route_kills(0);
    scr_ap_route_need("Toriel", global.flag[45] == 4, "At the end of the Ruins.#FIGHT her. Sparing her ends#the route.");
}
if (geno_area == 1)
{
    scr_ap_route_kills(1);
    scr_ap_route_need("Doggo", global.flag[52] == 1, "In the first guard post, in the#woods. Kill him.");
    scr_ap_route_need("Dogi", global.flag[53] == 1, "Dogamy and Dogaressa, past the#plate of spaghetti. Kill both.");
    scr_ap_route_need("Greater Dog", global.flag[54] == 1, "In the snow piles before the#long bridge. Kill it.");
    scr_ap_route_option("Lesser Dog", global.flag[55] == 1, "Near the Dog House. You may#skip it, but never spare it.");
    scr_ap_route_option("Snowdrake", global.flag[57] == 2, "A random monster. You may skip#it, but never spare it.");
    scr_ap_route_need("Papyrus", global.flag[67] == 1, "Empty Snowdin first, or the#route ends when you meet him.#Then kill him.");
}
if (geno_area == 2)
{
    scr_ap_route_kills(2);
    scr_ap_route_option("Shyren", global.flag[81] == 1, "In the dark hall by the statue#room. You may walk past her,#but never spare her.");
    scr_ap_route_need("Glad Dummy", global.flag[252] == 1, "At the end of the Garbage Dump.#Kill it.");
    scr_ap_route_need("Undyne", global.flag[251] == 1, "Empty Waterfall before the last#bridge, or the route ends.#Then attack Monster Kid.");
}
if (geno_area == 3)
{
    scr_ap_route_kills(3);
    scr_ap_route_need("Royal Guards", global.flag[402] == 1, "On the way up, before the#spiders. Kill both.");
    scr_ap_route_need("Muffet", global.flag[397] == 1, "In the spider parlor. Kill her.");
}
if (geno_area == 4)
{
    scr_ap_route_kills(3);
    scr_ap_route_need("Mettaton NEO", global.flag[425] == 1, "End of the CORE. Finish the#kills first, or the route ends.");
}
if (geno_area == 5)
{
    scr_ap_route_keys();
    scr_ap_route_need("Sans", global.xp >= 99999, "Last Corridor. Bring healing#items. Never spare him, and#attack when he falls asleep.");
    scr_ap_route_need("The end", 0, "Walk through the Throne Room.");
}
