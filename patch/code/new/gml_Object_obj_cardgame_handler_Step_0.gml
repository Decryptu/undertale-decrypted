if (state == "waiting")
{
    if (file_exists("game" + string(gameid) + "player" + string(other_playerid) + ".minigame"))
    {
        scr_read_cardgame_command(gameid, other_playerid);
        if (return_args[0] == "joined")
        {
            state = "starting";
            scr_send_cardgame_command("join");
        }
    }
}
else if (state == "starting")
{
    scr_cardgame_set_stats();
}
