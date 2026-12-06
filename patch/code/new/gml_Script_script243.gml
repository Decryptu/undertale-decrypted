var origin_room = asset_get_index(argument0);
var destination_room = asset_get_index(argument1);
var room_difference = 0;
if (room_next(origin_room) == destination_room)
{
    room_difference = 1;
}
else if (room_next(room_next(origin_room)) == destination_room)
{
    room_difference = 2;
}
else if (room_next(destination_room) == origin_room)
{
    room_difference = -1;
}
else if (room_next(room_next(destination_room)) == origin_room)
{
    room_difference = -2;
}
var orig_orig = "";
if (origin_room == 4 && destination_room == 5)
{
    orig_orig = "B";
}
else if (origin_room == 4 && destination_room == 44)
{
    orig_orig = "S";
}
else if (origin_room == 4 && destination_room == 82)
{
    orig_orig = "D";
}
else if (origin_room == 4 && destination_room == 139)
{
    orig_orig = "C";
}
else if (origin_room == 4 && destination_room == 216)
{
    orig_orig = "S";
}
else if (room_difference == 1)
{
    orig_orig = "B";
}
else if (room_difference == -1)
{
    orig_orig = "A";
}
else if (room_difference == 2)
{
    orig_orig = "D";
}
else if (room_difference == -2)
{
    orig_orig = "C";
}
else if ((origin_room == 68 && destination_room == 71) || (origin_room == 71 && destination_room == 68) || (origin_room == 95 && destination_room == 99) || (origin_room == 97 && destination_room == 99) || (origin_room == 99 && destination_room == 95) || (origin_room == 101 && destination_room == 104) || (origin_room == 104 && destination_room == 101) || (origin_room == 116 && destination_room == 124) || (origin_room == 124 && destination_room == 116) || (origin_room == 148 && destination_room == 153) || (origin_room == 162 && destination_room == 159) || (origin_room == 159 && destination_room == 162) || (origin_room == 153 && destination_room == 148) || (origin_room == 155 && destination_room == 148) || (origin_room == 171 && destination_room == 174) || (origin_room == 174 && destination_room == 171) || (origin_room == 246 && destination_room == 250) || (origin_room == 250 && destination_room == 246) || (origin_room == 251 && destination_room == 254) || (origin_room == 254 && destination_room == 251) || (origin_room == 139 && destination_room == 214) || (origin_room == 214 && destination_room == 139) || (origin_room == 78 && destination_room == 76) || (origin_room == 79 && destination_room == 76) || (origin_room == 76 && destination_room == 78))
{
    orig_orig = "T";
}
else if ((origin_room == 68 && destination_room == 74) || (origin_room == 74 && destination_room == 68) || (origin_room == 273 && destination_room == 97) || (origin_room == 97 && destination_room == 273) || (origin_room == 148 && destination_room == 151) || (origin_room == 151 && destination_room == 148) || (origin_room == 204 && destination_room == 200) || (origin_room == 200 && destination_room == 204) || (origin_room == 196 && destination_room == 203) || (origin_room == 203 && destination_room == 196) || (origin_room == 254 && destination_room == 260) || (origin_room == 260 && destination_room == 254) || (origin_room == 210 && destination_room == 189) || (origin_room == 189 && destination_room == 210) || (origin_room == 268 && destination_room == 95))
{
    orig_orig = "U";
}
else if ((origin_room == 19 && destination_room == 21) || (origin_room == 21 && destination_room == 19) || (origin_room == 27 && destination_room == 23) || (origin_room == 28 && destination_room == 31) || (origin_room == 31 && destination_room == 28) || (origin_room == 32 && destination_room == 38) || (origin_room == 38 && destination_room == 32) || (origin_room == 33 && destination_room == 37) || (origin_room == 37 && destination_room == 33) || (origin_room == 240 && destination_room == 236) || (origin_room == 232 && destination_room == 235) || (origin_room == 235 && destination_room == 232) || (origin_room == 221 && destination_room == 225) || (origin_room == 225 && destination_room == 221) || (origin_room == 68 && destination_room == 69) || (origin_room == 63 && destination_room == 66) || (origin_room == 66 && destination_room == 63) || (origin_room == 95 && destination_room == 97) || (origin_room == 97 && destination_room == 95) || (origin_room == 99 && destination_room == 123) || (origin_room == 123 && destination_room == 99) || (origin_room == 116 && destination_room == 99) || (origin_room == 171 && destination_room == 176) || (origin_room == 176 && destination_room == 171) || (origin_room == 181 && destination_room == 187) || (origin_room == 187 && destination_room == 181) || (origin_room == 182 && destination_room == 313) || (origin_room == 205 && destination_room == 198) || (origin_room == 198 && destination_room == 205) || (origin_room == 196 && destination_room == 204) || (origin_room == 204 && destination_room == 196) || (origin_room == 199 && destination_room == 206) || (origin_room == 201 && destination_room == 207) || (origin_room == 206 && destination_room == 199) || (origin_room == 207 && destination_room == 201) || (origin_room == 200 && destination_room == 208) || (origin_room == 208 && destination_room == 200) || (origin_room == 202 && destination_room == 209) || (origin_room == 209 && destination_room == 202) || (origin_room == 268 && destination_room == 94) || (origin_room == 95 && destination_room == 94) || (origin_room == 94 && destination_room == 95))
{
    orig_orig = "X";
}
else if (origin_room == 43 && destination_room == 4)
{
    orig_orig = "A";
}
else if (origin_room == 183 && destination_room == 314)
{
    orig_orig = "T";
}
else if ((origin_room == 212 && destination_room == 4) || (origin_room == 80 && destination_room == 68) || (origin_room == 44 && destination_room == 43) || (origin_room == 68 && destination_room == 80) || (origin_room == 97 && destination_room == 99) || (origin_room == 99 && destination_room == 116) || (origin_room == 76 && destination_room == 68) || (origin_room == 119 && destination_room == 122) || (origin_room == 122 && destination_room == 119) || (origin_room == 116 && destination_room == 99) || (origin_room == 99 && destination_room == 116) || (origin_room == 101 && destination_room == 104) || (origin_room == 104 && destination_room == 101) || (origin_room == 156 && destination_room == 213) || (origin_room == 157 && destination_room == 213) || (origin_room == 187 && destination_room == 213) || (origin_room == 214 && destination_room == 213) || (origin_room == 168 && destination_room == 213) || (origin_room == 169 && destination_room == 213) || origin_room == 213 || (origin_room == 212 && destination_room == 215) || (origin_room == 216 && destination_room == 215) || origin_room == 215 || (origin_room == 232 && destination_room == 235) || (origin_room == 235 && destination_room == 232) || (origin_room == 141 && destination_room == 242) || (origin_room == 242 && destination_room == 141) || (origin_room == 246 && destination_room == 261) || (origin_room == 261 && destination_room == 246) || (origin_room == 217 && destination_room == 230) || (origin_room == 230 && destination_room == 217) || (origin_room == 269 && destination_room == 268))
{
    orig_orig = "S";
}
else if ((origin_room == 68 && destination_room == 73) || (origin_room == 73 && destination_room == 68) || (origin_room == 116 && destination_room == 119) || (origin_room == 119 && destination_room == 116) || (origin_room == 148 && destination_room == 151) || (origin_room == 151 && destination_room == 148) || (origin_room == 97 && destination_room == 100) || (origin_room == 100 && destination_room == 97))
{
    orig_orig = "W";
}
else if ((origin_room == 75 && destination_room == 68) || (origin_room == 116 && destination_room == 122) || (origin_room == 122 && destination_room == 116))
{
    orig_orig = "V";
}
else if ((origin_room == 138 && destination_room == 4) || (origin_room == 188 && destination_room == 4) || (origin_room == 81 && destination_room == 4))
{
    orig_orig = "A";
}
else if (origin_room == 68 && destination_room == 311)
{
    orig_orig = "R";
}
else if ((origin_room == 68 && destination_room == 81) || (origin_room == 81 && destination_room == 68) || (origin_room == 65 && destination_room == 265) || (origin_room == 265 && destination_room == 65) || (origin_room == 99 && destination_room == 116) || (origin_room == 116 && destination_room == 99) || (origin_room == 124 && destination_room == 312) || (origin_room == 182 && destination_room == 313) || (origin_room == 181 && destination_room == 187) || (origin_room == 187 && destination_room == 181) || (origin_room == 188 && destination_room == 183) || (origin_room == 183 && destination_room == 188) || (origin_room == 220 && destination_room == 226) || (origin_room == 226 && destination_room == 220) || (origin_room == 232 && destination_room == 235) || (origin_room == 235 && destination_room == 232) || (origin_room == 128 && destination_room == 315) || (origin_room == 335 && destination_room == 76) || (origin_room == 76 && destination_room == 335))
{
    orig_orig = "X";
}
return orig_orig;
