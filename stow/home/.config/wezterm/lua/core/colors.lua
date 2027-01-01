local c = require("lua.core.profile").colors

return {
    inactive_pane_hsb = {
        saturation = 0.5,
        brightness = 0.4,
    },
    window_frame = {
        active_titlebar_bg = c.bg,
        inactive_titlebar_bg = c.bg,
    },
    colors = {
        background = c.bg,
        foreground = c.fg,
        cursor_bg = c.accent,
        cursor_border = c.accent,
        cursor_fg = c.bg,
        selection_bg = c.accent,
        selection_fg = c.bg,
        split = c.muted,
        ansi = { c.bg, c.red, c.green, c.yellow, c.accent, c.purple, c.cyan, c.fg },
        brights = { c.muted, c.red, c.green, c.yellow, c.accent, c.purple, c.cyan, c.fg },
        tab_bar = {
            background = c.bg,
            active_tab = { fg_color = c.accent, bg_color = c.bg },
            inactive_tab = { fg_color = c.fg, bg_color = c.bg },
            inactive_tab_hover = { fg_color = c.cyan, bg_color = c.bg },
        },
    },
}
