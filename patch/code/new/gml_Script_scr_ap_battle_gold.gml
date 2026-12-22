var gold_rate = global.ap_gold_rate;
if (global.ap_lucky_battles > 0 && global.goldreward[3] > 0)
{
    global.ap_lucky_battles -= 1;
    gold_rate *= 2;
}
global.goldreward[3] = round((global.goldreward[3] * gold_rate) / 100);
