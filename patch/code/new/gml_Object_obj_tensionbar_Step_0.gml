global.losstension = min(global.losstension, global.tension);
if (global.losstension > 0)
{
    km_t += 4;
    km_bonus = 0;
    if (global.inv >= 45)
    {
        km_bonus = choose(0, 1);
    }
    if (global.inv >= 60)
    {
        km_bonus = choose(0, 1, 1);
    }
    if (global.inv >= 75)
    {
        km_bonus = 3;
    }
    if (km_t >= (1 + km_bonus) && global.km >= 108)
    {
        km_t -= (1 + km_bonus);
        global.tension -= 5;
        global.losstension -= 5;
    }
    if (km_t >= (2 + (km_bonus * 2)) && global.km >= 81)
    {
        km_t -= (2 + (km_bonus * 2));
        global.tension -= 5;
        global.losstension -= 5;
    }
    if (km_t >= (5 + (km_bonus * 3)) && global.km >= 54)
    {
        km_t -= (5 + (km_bonus * 3));
        global.tension -= 5;
        global.losstension -= 5;
    }
    if (km_t >= (15 + (km_bonus * 5)) && global.km >= 27)
    {
        km_t -= (15 + (km_bonus * 5));
        global.tension -= 5;
        global.losstension -= 5;
    }
    if (km_t >= (30 + (km_bonus * 10)))
    {
        km_t -= (30 + (km_bonus * 10));
        global.tension -= 5;
        global.losstension -= 5;
    }
    if (global.tension < 0)
    {
        global.tension = 0;
    }
    if (global.losstension < 0)
    {
        global.losstension = 0;
    }
}
