var group = global.battlegroup;
if (global.ap_enemy_health == 100)
{
    exit;
}
if ((group >= 4 && group <= 18) || (group >= 28 && group <= 36) || (group >= 40 && group <= 43) || (group >= 50 && group <= 55) || (group >= 59 && group <= 68) || (group >= 77 && group <= 79) || (group >= 120 && group <= 134) || group == 141)
{
    global.monstermaxhp[argument0] = max(1, round((global.monstermaxhp[argument0] * global.ap_enemy_health) / 100));
    global.monsterhp[argument0] = global.monstermaxhp[argument0];
}
