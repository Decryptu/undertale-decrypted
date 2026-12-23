if (variable_global_exists("ap_route_popup"))
{
    exit;
}
ossafe_ini_open("config.ini");
global.ap_route_popup = ini_read_real("RouteHelper", "popup", 0);
ossafe_ini_close();
global.ap_route_row = 0;
global.ap_route_page = 0;
global.ap_route_count = 0;
global.ap_route_lines = 0;
global.ap_route_refresh = 0;
global.ap_route_alpha = 0;
global.ap_route_title = "";
global.ap_route_room = -1;
global.ap_route_limit = 0;
global.ap_route_spares = 0;
