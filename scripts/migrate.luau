-- Hebt Spielstände älterer Fassungen: [2] = der Held heißt in den Szenen "hero", Waffen heißen <name>_weapon
local function neu(name)
    if name == "held" then return "hero" end
    if name == "held_waffe" then return "hero_weapon" end
    return (string.gsub(name, "_waffe$", "_weapon"))
end

return {
    [2] = function(store)
        for _, ort in { "klamm", "hoehle" } do
            local alt = store._world and store._world[ort]
            if not alt then continue end
            local dinge = {}
            for name, was in alt do
                local an = type(was) == "table" and was.held
                if type(an) == "table" and type(an.by) == "string" then an.by = neu(an.by) end
                dinge[neu(name)] = was
            end
            store._world[ort] = dinge
        end
    end,
}
