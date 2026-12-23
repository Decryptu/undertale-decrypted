if (global.flag[454] == 1)
{
    scr_ap_route_add("Home keys", 1, "", "The chain is open.");
}
else if (global.gotplot[11] == "True" && global.gotplot[12] == "True")
{
    scr_ap_route_add("Home chain", 0, "", "You have the keys. Open the#chain in the first house of#New Home.");
}
else if (global.totalpieces > 0)
{
    scr_ap_route_add("Key Pieces", 0, string(global.pieces) + "/" + string(global.totalpieces), "Receive enough Key Pieces to#open the chain in New Home.");
}
else
{
    scr_ap_route_add("Home keys", 0, string((global.gotplot[11] == "True") + (global.gotplot[12] == "True")) + "/2", "Receive both New Home keys to#open the chain in New Home.");
}
