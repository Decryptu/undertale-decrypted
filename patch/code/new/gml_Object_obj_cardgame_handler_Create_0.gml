gameid = 0;
while (file_exists("game" + string(gameid) + "player1.minigame"))
{
    gameid += 1;
}
playerid = 0;
other_playerid = 1;
while (file_exists("game" + string(gameid) + "player" + string(playerid) + ".minigame"))
{
    playerid += 1;
}
if (playerid > 1)
{
    global.cardgame_error_reason = "Tried to join a full room.";
    room_goto(room_failed_cardgame_init);
}
else if (playerid == 0)
{
    other_playerid = 1;
}
else if (playerid == 1)
{
    other_playerid = 0;
}
state = "waiting";
scr_send_cardgame_command("join");
