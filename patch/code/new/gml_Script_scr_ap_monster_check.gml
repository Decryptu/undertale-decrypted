var monster_name = "";
switch (argument0)
{
    case 4:
    case 70:
        monster_name = "Froggit";
        break;
    case 5:
    case 72:
        monster_name = "Whimsun";
        break;
    case 6:
    case 12:
    case 74:
        monster_name = "Moldsmal";
        break;
    case 7:
    case 73:
        monster_name = "Migosp";
        break;
    case 8:
    case 75:
        monster_name = "Vegetoid";
        break;
    case 9:
    case 71:
        monster_name = "Loox";
        break;
    case 14:
        monster_name = "Lesser Dog";
        break;
    case 18:
        monster_name = "Snowdrake";
        break;
    case 19:
        monster_name = "Icecap";
        break;
    case 21:
        monster_name = "Jerry";
        break;
    case 22:
        monster_name = "Gyftrot";
        break;
    case 23:
        monster_name = "Aaron";
        break;
    case 24:
        monster_name = "Temmie";
        break;
    case 26:
        monster_name = "Moldbygg";
        break;
    case 28:
        monster_name = "Woshua";
        break;
    case 36:
        monster_name = "Tsunderplane";
        break;
    case 37:
        monster_name = "Vulkin";
        break;
    case 38:
        monster_name = "Pyrope";
        break;
    case 42:
        monster_name = "Madjick";
        break;
    case 43:
        monster_name = "Knight Knight";
        break;
    case 44:
        monster_name = "Final Froggit";
        break;
    case 45:
        monster_name = "Astigmatism";
        break;
    case 46:
        monster_name = "Whimsalot";
        break;
}
if (monster_name != "")
{
    scr_ap_event("Monster " + monster_name);
}
