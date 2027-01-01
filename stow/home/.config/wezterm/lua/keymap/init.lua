local act = require("wezterm").action
local keys = require("lua.core.profile").keys
local config = {
    leader = {
        key = keys["wezterm.leader"]:sub(3), -- C-x
        mods = "CTRL",
        timeout_milliseconds = 1000,
    },
    keys = {},
}

local names = {
    Space = " ",
    BSpace = "Backspace",
    Left = "LeftArrow",
    Right = "RightArrow",
    Up = "UpArrow",
    Down = "DownArrow",
}

local function bind(id, action)
    local key = assert(keys[id], id)
    table.insert(config.keys, {
        key = names[key] or key,
        mods = "LEADER",
        action = action,
    })
end

bind("wezterm.fullscreen", act.ToggleFullScreen)
bind("wezterm.copy", act.ActivateCopyMode)
bind("wezterm.quick_select", act.QuickSelect)
bind("pane.split_right", act.SplitPane({ direction = "Right", size = { Percent = 50 } }))
bind("pane.split_down", act.SplitPane({ direction = "Down", size = { Percent = 50 } }))
bind("wezterm.new_tab", act.SpawnTab("CurrentPaneDomain"))
bind("wezterm.previous_tab", act.ActivateTabRelative(-1))
bind("wezterm.next_tab", act.ActivateTabRelative(1))
for _, direction in ipairs({ "Left", "Down", "Up", "Right" }) do
    bind("pane." .. direction:lower(), act.ActivatePaneDirection(direction))
    bind("wezterm.resize_" .. direction:lower(), act.AdjustPaneSize({ direction, 5 }))
end
bind("wezterm.zoom", act.TogglePaneZoomState)
bind("wezterm.opacity", act.EmitEvent("toggle-opacity"))
bind("wezterm.font_size", act.EmitEvent("toggle-font-size"))

for i = 1, 8 do
    table.insert(config.keys, {
        key = tostring(i),
        mods = "LEADER",
        action = act.ActivateTab(i - 1),
    })
end

return config
