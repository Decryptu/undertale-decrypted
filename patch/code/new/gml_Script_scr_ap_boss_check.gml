if (instance_exists(obj_battlecontroller))
{
    global.ap_last_battle = global.battlegroup;
    for (var i = 0; i < 3; i++)
    {
        scr_ap_monster_check(global.monstertype[i]);
    }
    exit;
}
if (!instance_exists(obj_mainchara) || global.interact != 0)
{
    exit;
}
if (global.flag[70] >= 4)
{
    scr_ap_event("Monster Lesser Dog");
}
var boss_name = "";
var boss_done = 0;
var boss_slot = 0;
var last_battle = global.ap_last_battle;
global.ap_last_battle = 0;
if (room == room_ruins12)
{
    boss_name = "Napstablook";
    boss_slot = 911;
    boss_done = last_battle == 20 || !instance_exists(obj_napstablook1);
}
if (room == room_tundra5)
{
    boss_name = "Doggo";
    boss_slot = 912;
    boss_done = last_battle == 23 || global.flag[52] != 0;
}
if (room == room_tundra_snowpuzz)
{
    boss_name = "Dogamy and Dogaressa";
    boss_slot = 913;
    boss_done = last_battle == 25 || global.flag[53] != 0;
}
if (room == room_tundra_poffzone)
{
    boss_name = "Greater Dog";
    boss_slot = 914;
    boss_done = last_battle == 26 || global.flag[54] != 0;
}
if (room == room_water14)
{
    boss_name = "Shyren";
    boss_slot = 915;
    boss_done = last_battle == 44 || !instance_exists(obj_shyrentrigger);
}
if (room == room_water_trashzone2)
{
    boss_name = "Mad Dummy";
    boss_slot = 916;
    boss_done = last_battle == 45 || last_battle == 93 || !instance_exists(obj_dummytrigger);
}
if (room == room_fire_boysnightout)
{
    boss_name = "Royal Guards";
    boss_slot = 917;
    boss_done = last_battle == 49 || !instance_exists(obj_boysnightout);
}
if (room == room_fire_turn && scr_murderlv())
{
    boss_name = "Royal Guards";
    boss_slot = 917;
    boss_done = last_battle == 49 || !instance_exists(obj_killerboysnightout_event);
}
if (room == room_fire_spider)
{
    boss_name = "Muffet";
    boss_slot = 918;
    boss_done = last_battle == 56 || !instance_exists(obj_spidertalkevent);
}
if (boss_name != "" && boss_done)
{
    scr_ap_event("Boss " + boss_name);
    global.custom_savedata[boss_slot] = 1;
}
