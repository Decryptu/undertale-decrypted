myinteract = 3;
global.msc = 0;
global.typer = 5;
global.facechoice = 0;
global.faceemotion = 0;
global.msg[0] = "* (It is blocked.)/";
if (room == room_area1)
{
    global.msg[1] = "* (There is an&   indescribably-colored slot in&   the wall.)/";
    global.msg[2] = "* (You do not have something to&   fill the slot.)/%%";
    if (x == 300)
    {
        global.msg[0] = "* (It is blocked.)/";
        global.msg[1] = "* (There is a&   'Ruins'-colored&   slot in the wall.)/";
        global.msg[2] = "* (You do not have something to&   fill the slot.)/%%";
    }
    if (x == 379)
    {
        global.msg[0] = "* (It is blocked.)/";
        global.msg[1] = "* (There is a&   'Snowdin'-colored&   slot in the wall.)/";
        global.msg[2] = "* (You do not have something to&   fill the slot.)/%%";
    }
    if (x == 458)
    {
        global.msg[0] = "* (It is blocked.)/";
        global.msg[1] = "* (There is a&   'Waterfall'-colored&   slot in the wall.)/";
        global.msg[2] = "* (You do not have something to&   fill the slot.)/%%";
    }
    if (x == 537)
    {
        global.msg[0] = "* (It is blocked.)/";
        global.msg[1] = "* (There is a&   'Hotland'-colored&   slot in the wall.)/";
        global.msg[2] = "* (You do not have something to&   fill the slot.)/%%";
    }
    if (global.unlocked_buttons[-myplt] == 1)
    {
        global.msg[2] = "* (You put the key in&   the slot.)/%%";
        global.unlocked_buttons[-myplt] = 2;
    }
}
else
{
    global.msg[1] = "* (There is an&   indescribably-shaped slot in&   the rocks.)/";
    global.msg[2] = "* (You do not have something to&   fill the slot.)/%%";
    if (room == room_tundra_sanshouse)
    {
        global.msg[0] = "* (It is blocked.)/";
        global.msg[1] = "* (There is a&   'Complete Skeleton'-shaped&   slot in the rocks.)/";
        global.msg[2] = "* (You do not have something to&   fill the slot.)/%%";
    }
    if (room == room_water_friendlyhub)
    {
        global.msg[0] = "* (It is blocked.)/";
        global.msg[1] = "* (There is a 'Fish'-shaped slot&   in the rocks.)/";
        global.msg[2] = "* (You do not have something to&   fill the slot.)/%%";
    }
    if (room == room_fire_lab1)
    {
        global.msg[0] = "* (It is blocked.)/";
        global.msg[1] = "* (There is a&   'DT Extractor'-shaped slot&   in the rocks.)/";
        global.msg[2] = "* (You do not have something to&   fill the slot.)/%%";
    }
    if (global.gotplot[myplt] == "True")
    {
        global.msg[2] = "* (You put the item in&   the slot.)/%%";
        global.gotplot[myplt] = "True2";
    }
}
mydialoguer = instance_create(0, 0, obj_dialoguer);
talkedto += 1;
