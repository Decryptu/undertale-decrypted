var msg = argument0;
var splitBy = argument1;
var slot = 0;
var str2 = "";
var splits;
for (var i = 1; i < (string_length(msg) + 1); i++)
{
    var currStr = string_copy(msg, i, string_length(splitBy));
    if (currStr == splitBy)
    {
        splits[slot] = str2;
        slot++;
        i += (string_length(splitBy) - 1);
        str2 = "";
    }
    else
    {
        str2 = str2 + string_copy(currStr, 1, 1);
        splits[slot] = str2;
    }
}
return splits;
