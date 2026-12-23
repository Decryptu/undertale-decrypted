var problem_route = scr_ap_route_current();
if (problem_route == 3)
{
    if (global.geno != 1)
    {
        return "This file is not on GENOCIDE.#Only a new file on that route#can reach its ending.";
    }
    if (global.flag[27] != 0)
    {
        return "You spared someone or left too#early. GENOCIDE is over: load#your last SAVE.";
    }
    if (global.flag[26] <= -999)
    {
        return "You went on before the area was#empty. GENOCIDE is over: load#your last SAVE.";
    }
}
else if (global.rt == -1)
{
    return "This file is on GENOCIDE.#Only a new file can reach#another ending.";
}
if (problem_route == 2)
{
    if (global.ap_route_limit)
    {
        return "The goal of this seed is NEUTRAL.#The items PACIFIST needs are not#in it.";
    }
    if (global.kills > 0)
    {
        return "You killed someone. PACIFIST#needs 0 kills: load your last#SAVE.";
    }
    if (global.flag[350] == 2)
    {
        return "You left Undyne without water.#She will not be your friend:#load your last SAVE.";
    }
}
return "";
