global.ap_route_item[global.ap_route_count] = argument0;
global.ap_route_state[global.ap_route_count] = argument1;
global.ap_route_value[global.ap_route_count] = argument2;
global.ap_route_info[global.ap_route_count] = argument3;
if (argument2 == "")
{
    if (argument1 == 1)
    {
        global.ap_route_value[global.ap_route_count] = "DONE";
    }
    else if (argument1 == 2)
    {
        global.ap_route_value[global.ap_route_count] = "FAILED";
    }
    else if (argument1 == 3)
    {
        global.ap_route_value[global.ap_route_count] = "OPTIONAL";
    }
}
global.ap_route_count += 1;
