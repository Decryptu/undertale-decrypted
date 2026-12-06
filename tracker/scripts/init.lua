-- Undertale Decrypted PopTracker pack entry point.

local variant = Tracker.ActiveVariantUID
IS_ITEMS_ONLY = variant:find("items_only") ~= nil

-- Items and options
Tracker:AddItems("items/items.json")
Tracker:AddItems("items/options.json")

-- Logic helpers
ScriptHost:LoadScript("scripts/logic/logic.lua")

-- Maps and locations (standard variant)
if not IS_ITEMS_ONLY then
    Tracker:AddMaps("maps/maps.json")
    Tracker:AddLocations("locations/locations.json")
end

-- Layouts
Tracker:AddLayouts("layouts/items.json")
Tracker:AddLayouts("layouts/options.json")
Tracker:AddLayouts("layouts/tracker.json")
Tracker:AddLayouts("layouts/broadcast.json")

-- Archipelago autotracking
if PopVersion and PopVersion >= "0.18.0" then
    ScriptHost:LoadScript("scripts/autotracking/archipelago.lua")
end
