var walk_rate = global.ap_walk_speed;
if (global.ap_swift_time > 0)
{
    walk_rate = min(200, walk_rate + 50);
}
var walk_dx = sign(x - ap_walk_x);
var walk_dy = sign(y - ap_walk_y);
if (walk_rate <= 100 || global.interact != 0 || (walk_dx == 0 && walk_dy == 0) || place_meeting(x, y, obj_solidparent))
{
    global.ap_walk_rest = 0;
    exit;
}
global.ap_walk_rest += ((3 * (walk_rate - 100)) / 100);
while (global.ap_walk_rest >= 1)
{
    global.ap_walk_rest -= 1;
    if (walk_dx != 0 && !place_meeting(x + walk_dx, y, obj_solidparent))
    {
        x += walk_dx;
    }
    if (walk_dy != 0 && !place_meeting(x, y + walk_dy, obj_solidparent))
    {
        y += walk_dy;
    }
}
