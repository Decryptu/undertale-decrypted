scr_depth(0, 0, 0, 0, 0);
if (instance_exists(OBJ_WRITER) == 0 && myinteract == 4)
{
    myinteract = 5;
    ii = instance_create(0, 0, obj_itemswapper);
    ii.spec = 1;
    ii.boxtype = 777;
}
