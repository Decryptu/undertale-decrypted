if (!instance_exists(obj_battlecontroller) || global.battlegroup == 46 || global.battlegroup == 48 || global.battlegroup == 58 || global.battlegroup >= 255)
{
    global.ap_hp_seen = -1;
    global.ap_damage_rest = 0;
    exit;
}
if (global.ap_enemy_damage > 100 && global.ap_hp_seen > global.hp && global.hp > 0)
{
    if (global.ap_enemy_damage >= 1000)
    {
        global.hp = 0;
    }
    else
    {
        global.ap_damage_rest += (((global.ap_hp_seen - global.hp) * (global.ap_enemy_damage - 100)) / 100);
        var extra_damage = floor(global.ap_damage_rest);
        global.ap_damage_rest -= extra_damage;
        global.hp = max(0, global.hp - extra_damage);
    }
}
global.ap_hp_seen = global.hp;
