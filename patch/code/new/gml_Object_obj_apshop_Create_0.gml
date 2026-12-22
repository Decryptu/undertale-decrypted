murder = 0;
if (scr_murderlv())
{
    murder = 1;
}
instance_create(0, 0, obj_fader);
vol = 0.8;
if (global.flag[7] == 0)
{
    shopmus = caster_load("music/dogsong.ogg");
    caster_loop(shopmus, vol, 1);
    if (murder == 1)
    {
        caster_set_pitch(shopmus, 0.2);
    }
}
menumax = 3;
menu = 0;
buy_alt = 0;
menuc[0] = 0;
menuc[1] = 0;
menuc[2] = 0;
menuc[3] = 0;
menuc[4] = 0;
item0pic = 46;
item1pic = 46;
item2pic = 46;
item3pic = 46;
buy_alt_offset = 0;
if (global.temflake)
{
    item[0] = 22;
    item[1] = 22;
    item[2] = 22;
    item[3] = 22;
}
else
{
    item[0] = 1;
    item[1] = 10;
    item[2] = 38;
    item[3] = 26;
}
slot_count = 0;
if (file_exists("hub_shop_count"))
{
    file2 = file_text_open_read("hub_shop_count");
    slot_count = file_text_read_real(file2);
    file_text_close(file2);
    file = file_text_open_append("scout");
    for (var i = 0; i < slot_count; i++)
    {
        file_text_write_string(file, string((i + 1) - 12000));
        file_text_writeln(file);
    }
    file_text_close(file);
}
sell = 0;
bought = 0;
mainmessage = 0;
itemcost[0] = 20;
itemcost[1] = 48;
itemcost[2] = 40;
itemcost[3] = 54;
minimenuy = 120;
global.typer = 23;
scr_setfont(fnt_maintext);
sidemessage = 0;
selling = 0;
global.msc = 0;
glow = 0;
shx = 130;
soldo = 0;
global.faceemotion = 0;
an = 0;
barkpage = -1;
barkwriter = -4;
surprised = 0;
