local wezterm = require("wezterm")
local colors = require("lua.core.profile").colors
local config = {}

local mux = wezterm.mux
wezterm.on("gui-startup", function()
    local _, _, window = mux.spawn_window({})
    window:gui_window():maximize()
end)
config.window_background_opacity = 0.85
wezterm.on("toggle-opacity", function(window)
    local overrides = window:get_config_overrides() or {}
    if not overrides.window_background_opacity then
        overrides.window_background_opacity = 1
    else
        overrides.window_background_opacity = nil
    end
    window:set_config_overrides(overrides)
end)
wezterm.on("update-right-status", function(window, _)
    local leader = ""
    if window:leader_is_active() then
        leader = "LEADER"
    end
    window:set_right_status(wezterm.format({
        { Foreground = { Color = colors.accent } },
        { Background = { Color = colors.bg } },
        { Text = leader },
    }))
end)
function Basename(s)
    return string.gsub(s, "(.*[/\\])(.*)", "%2")
end
wezterm.on("format-tab-title", function(tab, _, _, _, _, _)
    local pane = tab.active_pane
    local title = tab.tab_index + 1 .. " " .. pane.title .. " / " .. Basename(pane.foreground_process_name)
    if pane.is_zoomed then
        title = tab.tab_index + 1 .. " " .. pane.title .. " / " .. Basename(pane.foreground_process_name) .. " Z"
    end
    return {
        { Text = " " .. title .. " " },
    }
end)
config.tab_bar_at_bottom = true
config.window_padding = {
    left = 0,
    right = 0,
    top = 0,
    bottom = 0,
}
config.show_new_tab_button_in_tab_bar = false
-- config.default_cursor_style = "SteadyBar"

return config
