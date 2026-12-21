var original_group = argument0;
global.ap_regular_encounter = original_group;
if (!file_exists("monster_encounters.map"))
{
    return original_group;
}
var encounter_file = file_text_open_read("monster_encounters.map");
if (encounter_file < 0)
{
    return original_group;
}
while (!file_text_eof(encounter_file))
{
    var base_group = file_text_read_real(encounter_file);
    file_text_readln(encounter_file);
    var replacement_group = file_text_read_real(encounter_file);
    file_text_readln(encounter_file);
    if (base_group == original_group && replacement_group > 0)
    {
        file_text_close(encounter_file);
        global.ap_regular_encounter = replacement_group;
        return replacement_group;
    }
}
file_text_close(encounter_file);
return original_group;
