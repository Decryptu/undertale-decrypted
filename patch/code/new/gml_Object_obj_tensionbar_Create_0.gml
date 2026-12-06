tsiner = 0;
global.tensionselect = 0;
global.tension = 0;
global.losstension = 0;
apparent = global.tension;
current = global.tension;
change = 0;
km_t = 0;
km_bonus = 0;
changetimer = 15;
red = 0;
redtimer = 0;
xx = 0;
yy = 0;
y = yy + 40;
x = xx - 40;
hspeed = 13;
friction = 1;
flashsiner = 0;
if (global.custom_savedata[9] == 0)
{
    instance_destroy(-1);
}
