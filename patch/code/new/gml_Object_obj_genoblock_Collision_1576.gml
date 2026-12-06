if (global.interact == 0)
{
    global.interact = 1;
    con = 1;
    global.msc = 0;
    global.typer = 5;
    global.facechoice = 0;
    global.msg[0] = "* There are some left./%%";
    instance_create(0, 0, obj_dialoguer);
}
