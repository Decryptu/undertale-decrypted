switch (argument0)
{
    case 3:
    case 4:
    case 70:
        return "Compliment or Threat";
    case 5:
        return "Spare it right away";
    case 6:
    case 12:
        return "Spare it right away";
    case 7:
    case 73:
        return "Spare the others first";
    case 8:
        return "Dinner, then eat the greens";
    case 9:
        return "Don't Pick On";
    case 10:
        return "Keep choosing Spare";
    case 11:
        return "Cheer, again and again";
    case 13:
        return "Stay still, then Pet";
    case 14:
        return "Pet";
    case 15:
    case 16:
        return "Roll Around, Re-sniff, Pet both";
    case 17:
        return "Beckon, Pet, Play, Pet";
    case 18:
        if (instance_exists(obj_snowdrake))
        {
            return "Laugh after his joke";
        }
        return "Agree after his joke";
    case 19:
        return "Ignore its hat";
    case 20:
        return "Spare it";
    case 21:
        return "Ditch, or spare the others";
    case 22:
        return "Undecorate, or Gift";
    case 23:
        return "Flex 3 times";
    case 24:
        return "Feed Temmie Flakes";
    case 25:
        return "Keep choosing Spare";
    case 26:
        return "Unhug, or keep away";
    case 28:
        return "Clean, then touch the green drops";
    case 29:
        return "Hum, again and again";
    case 31:
        return "Let its own magic hit it";
    case 32:
        return "Block, then flee";
    case 34:
        return "After RG 02: Whisper";
    case 35:
        return "Clean Armor, again and again";
    case 36:
        return "Approach, then stay near its bombs";
    case 37:
        return "Encourage, or Hug";
    case 38:
        return "Heat Up twice";
    case 39:
        return "Survive, or Pay";
    case 41:
        return "Fake Attack";
    case 42:
        return "Talk";
    case 43:
        return "Sing, again and again";
    case 44:
        return "Mystify";
    case 45:
        return "Do what it asks";
    case 46:
        return "Pray";
    case 50:
        return "Turn";
    case 51:
        return "Pose, Boast, use items";
    case 52:
        return "Talk, then you must FIGHT";
    case 54:
        return "Mystify, Pick On, Pray";
    case 55:
        return "Laugh at the jokes";
    case 57:
        return "Beckon, Play, Pet";
    case 99:
        return "Endure, and ACT";
}
return "";
