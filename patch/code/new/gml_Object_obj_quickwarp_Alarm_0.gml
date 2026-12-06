myinteract = 4;
if (global.saw_warp_text == 0)
{
    global.typer = 5;
    global.facechoice = 0;
    global.faceemotion = 0;
    global.msc = 0;
    global.saw_warp_text = 1;
    global.msg[0] = " * This isn't yours... &   But...?/%%";
    mydialoguer = instance_create(0, 0, obj_dialoguer);
}
