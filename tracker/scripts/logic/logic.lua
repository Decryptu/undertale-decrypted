-- Logic helper functions for Undertale Beta PopTracker access and visibility rules.

function has(code, amount)
    local count = Tracker:ProviderCountForCode(code)
    local needed = tonumber(amount) or 1
    return count >= needed
end

function route_is(name)
    return has("route_" .. name)
end

function is_pacifist_route()
    return route_is("pacifist") or route_is("all")
end

function is_genocide_route()
    return route_is("genocide") or route_is("all")
end

function is_not_genocide()
    return not route_is("genocide")
end

function bonus_enabled()
    return has("opt_bonus")
end

function dog_residue_rando()
    return has("opt_dog_residue")
end

function spare_sanity_enabled()
    return has("opt_spare_sanity") and is_not_genocide()
end

function kill_sanity_enabled()
    return has("opt_kill_sanity") and is_genocide_route()
end

function rando_love_enabled()
    return has("opt_rando_love") and is_genocide_route()
end

function rando_stats_enabled()
    return has("opt_rando_stats") and is_genocide_route()
end

function save_points_enabled()
    return has("opt_save_points")
end

function mini_bosses_enabled()
    return has("opt_mini_bosses")
end

function monsters_enabled()
    return has("opt_monsters")
end

function landmarks_enabled()
    return has("opt_landmarks") or has("opt_all_rooms")
end

function all_rooms_enabled()
    return has("opt_all_rooms")
end

function has_home_keys()
    if has("opt_key_hunt") then
        local needed = Tracker:ProviderCountForCode("opt_key_pieces")
        if needed < 1 then needed = 5 end
        return has("key_piece", needed)
    end
    return has("left_home_key") and has("right_home_key")
end

function can_clear_papyrus()
    return has("snowdin_key") and has("jump")
end

function can_clear_undyne()
    return has("waterfall_key") and has("spear_shield")
end

function can_clear_muffet()
    return has("hotland_key") and has("loose_strings")
end

function can_meet_muffet()
    return is_genocide_route() or can_clear_muffet()
end

function can_clear_mettaton()
    if is_genocide_route() then
        return has("hotland_key")
    end
    return has("hotland_key") and has("yellow_bullets")
end

function can_papyrus_date()
    return is_pacifist_route() and can_clear_papyrus() and has("complete_skeleton")
end

function can_undyne_date()
    return can_papyrus_date() and can_clear_undyne() and has("fish")
end

function can_alphys_date()
    return can_undyne_date() and has("hotland_key") and has("undyne_letter")
end

function can_true_lab()
    return can_alphys_date() and has("dt_extractor")
end

function has_infinite_gold()
    if has("waterfall_key") then
        if not has("opt_dog_residue") or has("dog_residue") then
            return true
        end
    end
    return has("snowdin_key") or has("hotland_key")
end
