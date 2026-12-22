-- Archipelago auto-tracking for Undertale Beta (Undertale Decrypted).

ScriptHost:LoadScript("scripts/autotracking/item_mapping.lua")
ScriptHost:LoadScript("scripts/autotracking/location_mapping.lua")

CUR_INDEX = -1
SLOT_DATA = nil

local ROUTE_STAGES = {
    neutral = 0,
    pacifist = 1,
    genocide = 2,
    all_routes = 3,
}

local function set_toggle(code, active)
    local obj = Tracker:FindObjectForCode(code)
    if obj then
        obj.Active = active and true or false
    end
end

local function set_consumable(code, count)
    local obj = Tracker:FindObjectForCode(code)
    if obj then
        obj.AcquiredCount = count or 0
    end
end

local function set_stage(code, stage)
    local obj = Tracker:FindObjectForCode(code)
    if obj then
        obj.CurrentStage = stage or 0
    end
end

local function reset_items()
    for _, mapping in pairs(ITEM_MAPPING) do
        local code = mapping[1]
        local kind = mapping[2]
        local obj = Tracker:FindObjectForCode(code)
        if obj then
            if kind == "toggle" then
                obj.Active = false
            elseif kind == "consumable" then
                obj.AcquiredCount = obj.MinCount or 0
            elseif kind == "progressive" then
                obj.CurrentStage = 0
                obj.Active = false
            end
        end
    end
end

local function reset_locations()
    for _, locs in pairs(LOCATION_MAPPING) do
        for _, path in ipairs(locs) do
            if path:sub(1, 1) == "@" then
                local obj = Tracker:FindObjectForCode(path)
                if obj then
                    obj.AvailableChestCount = obj.ChestCount
                end
            end
        end
    end
end

local function apply_slot_data(slot_data)
    if not slot_data then
        return
    end
    SLOT_DATA = slot_data

    local route = slot_data["route_required"] or "neutral"
    set_stage("opt_route", ROUTE_STAGES[route] or 0)
    set_toggle("opt_key_hunt", slot_data["key_hunt"] == true or slot_data["key_hunt"] == 1)
    set_consumable("opt_key_pieces", tonumber(slot_data["key_pieces"]) or 5)
    set_toggle("opt_bonus", slot_data["bonus_locations"] ~= false and slot_data["bonus_locations"] ~= 0)
    set_toggle("opt_dog_residue", slot_data["rando_dog_residue"] == true or slot_data["rando_dog_residue"] == 1)
    set_toggle("opt_spare_sanity", slot_data["spare_sanity"] ~= nil and slot_data["spare_sanity"] ~= "off" and slot_data["spare_sanity"] ~= 0 and slot_data["spare_sanity"] ~= false)
    set_toggle("opt_kill_sanity", slot_data["kill_sanity"] ~= nil and slot_data["kill_sanity"] ~= "off" and slot_data["kill_sanity"] ~= 0 and slot_data["kill_sanity"] ~= false)
    set_toggle("opt_rando_love", slot_data["rando_love"] == true or slot_data["rando_love"] == 1)
    set_toggle("opt_rando_stats", slot_data["rando_stats"] == true or slot_data["rando_stats"] == 1)
    set_toggle("opt_save_points", slot_data["save_point_checks"] == true or slot_data["save_point_checks"] == 1)
    set_toggle("opt_mini_bosses", slot_data["mini_boss_checks"] == true or slot_data["mini_boss_checks"] == 1)
    set_toggle("opt_monsters", slot_data["monster_checks"] == true or slot_data["monster_checks"] == 1)
    local exploration = slot_data["exploration_checks"]
    set_toggle("opt_landmarks", exploration == "landmarks" or exploration == "all_rooms")
    set_toggle("opt_all_rooms", exploration == "all_rooms")

    -- Precollected SOUL abilities when not randomized
    if not slot_data["rando_item_button"] then set_toggle("item_button", true) end
    if not slot_data["rando_jump"] then set_toggle("jump", true) end
    if not slot_data["rando_shoot"] or route == "genocide" then set_toggle("yellow_bullets", true) end
    if not slot_data["rando_strings"] then set_toggle("loose_strings", true) end
    if not slot_data["rando_shield"] then set_toggle("spear_shield", true) end

    -- Starting area key(s)
    local start_area = slot_data["starting_area"]
    if start_area == "all" then
        set_toggle("ruins_key", true)
        set_toggle("snowdin_key", true)
        set_toggle("waterfall_key", true)
        set_toggle("hotland_key", true)
    elseif start_area == "ruins" then
        set_toggle("ruins_key", true)
    elseif start_area == "snowdin" then
        set_toggle("snowdin_key", true)
    elseif start_area == "waterfall" then
        set_toggle("waterfall_key", true)
    elseif start_area == "hotland" then
        set_toggle("hotland_key", true)
    end
end

function onClear(slot_data)
    CUR_INDEX = -1
    reset_items()
    reset_locations()
    apply_slot_data(slot_data)
end

function onItem(index, item_id, item_name, player_number)
    if index <= CUR_INDEX then
        return
    end
    CUR_INDEX = index

    local mapping = ITEM_MAPPING[item_id]
    if not mapping then
        return
    end

    local code = mapping[1]
    local kind = mapping[2]
    local obj = Tracker:FindObjectForCode(code)
    if not obj then
        return
    end

    if kind == "toggle" then
        obj.Active = true
    elseif kind == "consumable" then
        obj.AcquiredCount = obj.AcquiredCount + obj.Increment
    elseif kind == "progressive" then
        if obj.Active then
            obj.CurrentStage = obj.CurrentStage + 1
        else
            obj.Active = true
        end
    end
end

function onLocation(location_id, location_name)
    local locs = LOCATION_MAPPING[location_id]
    if not locs then
        return
    end
    for _, path in ipairs(locs) do
        if path:sub(1, 1) == "@" then
            local obj = Tracker:FindObjectForCode(path)
            if obj then
                obj.AvailableChestCount = math.max(0, obj.AvailableChestCount - 1)
            end
        end
    end
end

Archipelago:AddClearHandler("undertale_clear", onClear)
Archipelago:AddItemHandler("undertale_item", onItem)
Archipelago:AddLocationHandler("undertale_location", onLocation)
