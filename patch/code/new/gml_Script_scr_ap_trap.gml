ap_trap_text = "";
if (argument0 == 10011)
{
    global.ap_ambush = 1;
    ap_trap_text = "* (You feel surrounded.)/%";
}
if (argument0 == 10012)
{
    global.hp = 1;
    ap_trap_text = "* (Your HP was drained.)/%";
}
if (argument0 == 10013)
{
    var stolen_gold = ceil(global.gold / 4);
    global.gold -= stolen_gold;
    ap_trap_text = "* (Someone stole " + string(stolen_gold) + "G.)/%";
}
if (argument0 == 10014)
{
    global.ap_flip_time += 450;
    ap_trap_text = "* (Your legs feel backwards.)/%";
}
if (argument0 == 10015)
{
    global.ap_dark_time += 600;
    ap_trap_text = "* (The lights went out.)/%";
}
if (argument0 == 10016)
{
    global.ap_dog_time += 450;
    ap_trap_text = "* (Something fluffy is coming.)/%";
}
return ap_trap_text;
