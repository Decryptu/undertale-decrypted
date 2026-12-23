var paci_area = argument0;
if (paci_area < 4)
{
    scr_ap_route_shared(paci_area);
}
var paci_papyrus = scr_ap_route_checked(67) || global.flag[67] == 1 || global.flag[88] > 0;
var paci_hangout = scr_ap_route_checked(56) || global.flag[88] >= 4;
var paci_undyne = scr_ap_route_checked(68) || global.flag[354] == 2;
var paci_cooking = scr_ap_route_checked(57) || global.flag[389] >= 3;
var paci_mettaton = scr_ap_route_checked(62) || global.flag[425] == 1 || global.flag[492] == 1 || global.flag[493] >= 8;
var paci_date = scr_ap_route_checked(63) || global.flag[493] >= 10;
if (paci_area == 0)
{
    scr_ap_route_option("Napstablook", global.custom_savedata[911] == 1, "Blocks the hall. Cheer him up,#or talk him into leaving.");
    scr_ap_route_option("Toriel", scr_ap_route_checked(66) || global.flag[45] >= 4, "In her basement. Keep choosing#Spare. She stops hurting you#when your HP is low.");
}
if (paci_area == 1)
{
    scr_ap_route_option("Doggo", global.custom_savedata[912] == 1, "Stay still in his blue attacks,#then Pet and Spare him.");
    scr_ap_route_option("Dogi", global.custom_savedata[913] == 1, "Roll Around, Re-sniff, then Pet#both dogs.");
    scr_ap_route_option("Greater Dog", global.custom_savedata[914] == 1, "Beckon, Pet, Play, then Pet it#again.");
    scr_ap_route_need("Papyrus", paci_papyrus, "In the fog after the town.#Spare him until he gives up.");
    var hangout_info = "Meet Papyrus at his house.";
    if (!paci_papyrus)
    {
        hangout_info = "Beat Papyrus without killing#first.";
    }
    else if (global.gotplot[3] == "False" && !paci_hangout)
    {
        hangout_info = "Receive the Complete Skeleton,#then meet him at his house.";
    }
    scr_ap_route_need("Papyrus hangout", paci_hangout, hangout_info);
    var letter_info = "Undyne waits near Papyrus's#house with a letter.";
    if (global.flag[493] < 8)
    {
        letter_info = "Undyne calls you once she is a#friend and Mettaton is beaten.";
    }
    scr_ap_route_option("Undyne's check", scr_ap_route_checked(33) || global.flag[494] == 3, letter_info);
}
if (paci_area == 2)
{
    scr_ap_route_option("Shyren", global.custom_savedata[915] == 1, "In the dark hall by the statue#room. Hum until she is happy.");
    scr_ap_route_option("Mad Dummy", global.custom_savedata[916] == 1, "Garbage Dump. Dodge so that its#own magic hits it.");
    scr_ap_route_need("Undyne", paci_undyne, "Face her arrows and flee when#you can. In Hotland, give her#water from the cooler.");
    var cooking_info = "Visit Undyne with Papyrus at#her house.";
    if (!paci_undyne || !paci_hangout)
    {
        cooking_info = "Survive Undyne and finish the#Papyrus hangout first.";
    }
    else if (global.gotplot[4] == "False" && !paci_cooking)
    {
        cooking_info = "Receive the Fish, then go to#her house.";
    }
    scr_ap_route_need("Undyne cook-off", paci_cooking, cooking_info);
    var date_info = "The Garbage Dump. Start it at#the lab door in Hotland.";
    if (global.flag[493] == 10)
    {
        date_info = "Walk out of the Garbage Dump:#Papyrus calls about the lab.";
    }
    scr_ap_route_need("Alphys date", paci_date, date_info);
}
if (paci_area == 3)
{
    scr_ap_route_option("Royal Guards", global.custom_savedata[917] == 1, "Clean RG 02's armor, then#Whisper to RG 01.");
    scr_ap_route_option("Muffet", global.custom_savedata[918] == 1, "Dodge until her pet's snack#time, or Pay her.");
    var door_info = "Slide the letter under the lab#door to start the date.";
    if (global.gotplot[5] == "False")
    {
        door_info = "Receive the Undyne Letter for#the lab door.";
    }
    else if (!paci_cooking || !paci_mettaton)
    {
        door_info = "You have the letter. Finish the#cook-off and Mettaton first.";
    }
    scr_ap_route_need("Letter to Alphys", paci_date || global.gotplot[5] == "Used", door_info);
    var lab_info = "Go through the open door in#Alphys's lab.";
    if (global.gotplot[6] == "False")
    {
        lab_info = "Receive the DT Extractor to#open the way in the lab.";
    }
    else if (!paci_date || global.flag[493] < 11)
    {
        lab_info = "Finish the date with Alphys and#take the call after it.";
    }
    scr_ap_route_need("True Lab door", global.flag[493] >= 12 || global.flag[479] == 1, lab_info);
}
if (paci_area == 4)
{
    var mett_info = "End of the CORE. Turn him#around, then raise the ratings#with ACT and items.";
    scr_ap_route_need("Mettaton", paci_mettaton, mett_info);
}
if (paci_area == 5)
{
    scr_ap_route_keys();
    var end_info = "Meet Asgore, then endure. SAVE#your friends with ACT.";
    if (global.flag[493] < 12)
    {
        end_info = "Finish the True Lab first, or#you only get the NEUTRAL end.";
    }
    scr_ap_route_need("Asriel", global.flag[7] == 1, end_info);
    scr_ap_route_need("Go home", 0, "Leave through the barrier to#end the game.");
}
if (paci_area == 6)
{
    scr_ap_route_need("Red key", global.flag[481] >= 2, "In the sinks of the first room.");
    scr_ap_route_need("Blue key", global.flag[482] >= 2, "Past the fridges.");
    scr_ap_route_need("Green key", global.flag[483] >= 2, "Behind the bathroom curtain.");
    scr_ap_route_need("Yellow key", global.flag[484] >= 2, "On one of the beds.");
    var slots_open = (global.flag[481] == 3) + (global.flag[482] == 3) + (global.flag[483] == 3) + (global.flag[484] == 3);
    var slots_state = 0;
    if (slots_open == 4 || global.flag[493] >= 12)
    {
        slots_state = 1;
        slots_open = 4;
    }
    scr_ap_route_add("Key slots", slots_state, string(slots_open) + "/4", "Put each key in the slot of its#color.");
    scr_ap_route_need("Power", global.flag[493] >= 12, "Turn the power on behind the#door that the keys open.");
}
