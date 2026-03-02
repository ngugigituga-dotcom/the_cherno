-- tools/mpv_autopause_chapters.lua
-- Auto-pause when mpv reaches the end of a chapter (requires chapters in file).
-- Toggle on/off with: Shift+p (configurable below)

local mp = require 'mp'
local enabled = true

local function get_chapters()
    return mp.get_property_native("chapter-list") or {}
end

local function pause()
    mp.set_property_native("pause", true)
end

local function on_time()
    if not enabled then return end
    local chapters = get_chapters()
    if #chapters == 0 then return end

    local chap = mp.get_property_number("chapter", -1)
    if chap < 0 then return end

    local pos = mp.get_property_number("time-pos", 0)
    -- chapter-list entries have "time" for chapter start; end is next chapter start (or duration)
    local this_start = chapters[chap + 1] and chapters[chap + 1].time or nil
    local next_start = chapters[chap + 2] and chapters[chap + 2].time or nil
    if not this_start or not next_start then return end

    -- pause very close to next chapter
    if pos >= (next_start - 0.05) then
        pause()
        mp.osd_message("Paused: end of segment " .. tostring(chap + 1), 2.0)
    end
end

mp.add_periodic_timer(0.05, on_time)

mp.add_key_binding("P", "toggle_autopause_chapters", function()
    enabled = not enabled
    mp.osd_message("Auto-pause chapters: " .. (enabled and "ON" or "OFF"), 2.0)
end)
