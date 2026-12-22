global.ap_encounter_rate = 100;
global.ap_gold_rate = 100;
global.ap_enemy_damage = 100;
if (file_exists("ap_modifiers.txt"))
{
    var modifier_file = file_text_open_read("ap_modifiers.txt");
    if (modifier_file >= 0)
    {
        global.ap_encounter_rate = max(1, file_text_read_real(modifier_file));
        file_text_readln(modifier_file);
        global.ap_gold_rate = file_text_read_real(modifier_file);
        file_text_readln(modifier_file);
        global.ap_enemy_damage = file_text_read_real(modifier_file);
        file_text_close(modifier_file);
    }
}
