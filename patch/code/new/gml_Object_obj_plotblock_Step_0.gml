if (room == room_area1)
{
    if (image_alpha > 0 && global.unlocked_buttons[-myplt] == 2 && instance_exists(obj_dialoguer) == 0)
    {
        image_alpha -= 0.1;
        global.interact = 1;
    }
    if (image_alpha <= 0 && global.unlocked_buttons[-myplt] == 2 && instance_exists(obj_dialoguer) == 0)
    {
        myinteract = 3;
        global.unlocked_buttons[-myplt] = 3;
        global.interact = 1;
        global.msc = 0;
        global.typer = 5;
        global.facechoice = 0;
        global.faceemotion = 0;
        global.msg[0] = "* (The wall inexplicably&   vanishes.)/%%";
        mydialoguer = instance_create(0, 0, obj_dialoguer);
    }
    if (image_alpha > 0 && global.unlocked_buttons[-myplt] == 3)
    {
        image_alpha -= 0.1;
    }
    if (image_alpha <= 0 && global.unlocked_buttons[-myplt] == 3 && instance_exists(obj_dialoguer) == 0)
    {
        instance_destroy();
    }
}
else
{
    if (image_alpha > 0 && global.gotplot[myplt] == "True2" && instance_exists(obj_dialoguer) == 0)
    {
        image_alpha -= 0.1;
        global.interact = 1;
    }
    if (image_alpha <= 0 && global.gotplot[myplt] == "True2" && instance_exists(obj_dialoguer) == 0)
    {
        myinteract = 3;
        global.gotplot[myplt] = "Used";
        global.interact = 1;
        global.msc = 0;
        global.typer = 5;
        global.facechoice = 0;
        global.faceemotion = 0;
        global.msg[0] = "* (The rocks inexplicably&   vanish.)/%%";
        mydialoguer = instance_create(0, 0, obj_dialoguer);
    }
    if (image_alpha > 0 && global.gotplot[myplt] == "Used")
    {
        image_alpha -= 0.1;
    }
    if (image_alpha <= 0 && global.gotplot[myplt] == "Used" && instance_exists(obj_dialoguer) == 0)
    {
        instance_destroy();
    }
    if (global.rt != 1 && (myplt == 4 || myplt == 6 || myplt == 3))
    {
        instance_destroy();
    }
}
scr_depth(0, 0, 0, 0, 0);
event_inherited();
