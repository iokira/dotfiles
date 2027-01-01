local profile = require("core.profile")
local c, plugins = profile.colors, profile.plugins

local function nightfox_palette(light)
    local Color = require("nightfox.lib.color")
    local Shade = require("nightfox.lib.shade")
    local bg, fg = Color(c.bg), Color(c.fg)
    local function shade(color)
        return Shade.new(color, 0.15, -0.15, light)
    end
    return {
        black = shade(light and c.fg or c.bg),
        red = shade(c.red),
        green = shade(c.green),
        yellow = shade(c.yellow),
        blue = shade(c.accent),
        magenta = shade(c.purple),
        cyan = shade(c.cyan),
        white = shade(light and c.bg or c.fg),
        orange = shade(c.orange),
        pink = shade(c.purple),
        comment = c.muted,
        bg0 = c.bg,
        bg1 = c.bg,
        bg2 = bg:blend(fg, 0.06):to_css(),
        bg3 = bg:blend(fg, 0.12):to_css(),
        bg4 = bg:blend(fg, 0.24):to_css(),
        fg0 = c.fg,
        fg1 = c.fg,
        fg2 = fg:blend(bg, 0.2):to_css(),
        fg3 = c.muted,
        sel0 = bg:blend(fg, 0.12):to_css(),
        sel1 = bg:blend(Color(c.accent), 0.4):to_css(),
    }
end

local function status_mode(background, foreground)
    return {
        a = { fg = foreground or c.bg, bg = background, gui = "bold" },
        b = { fg = c.muted, bg = c.bg },
        c = { fg = c.muted },
    }
end

return {
    -- nightfox
    {
        "EdenEast/nightfox.nvim",
        cond = plugins["nvim.nightfox.nvim"],
        lazy = true,
        event = "VimEnter",
        config = function()
            local light = vim.o.background == "light"
            local scheme = light and "dayfox" or "carbonfox"
            require("nightfox").setup({
                options = { transparent = true },
                palettes = { [scheme] = nightfox_palette(light) },
            })
            vim.cmd.colorscheme(scheme)
        end,
    },

    -- lualine
    {
        "nvim-lualine/lualine.nvim",
        cond = plugins["nvim.lualine.nvim"],
        lazy = true,
        event = "VimEnter",
        dependencies = { "nvim-tree/nvim-web-devicons" },
        config = function()
            local filename = { "filename" }
            if plugins["nvim.nvim-navic"] then
                require("nvim-navic")
                table.insert(filename, "navic")
            end
            local function show_macro_recording()
                local recording_register = vim.fn.reg_recording()
                if recording_register == "" then
                    return ""
                else
                    return "Recording @" .. recording_register
                end
            end
            local status = {}
            if plugins["nvim.noice.nvim"] then
                local noice = require("noice").api.status
                for _, item in ipairs({ noice.search, noice.command }) do
                    table.insert(status, { item.get, cond = item.has, color = { fg = c.orange } })
                end
            end
            vim.list_extend(status, {
                { show_macro_recording, color = { fg = c.orange } },
                "encoding",
                "fileformat",
                "filetype",
            })
            require("lualine").setup({
                sections = {
                    lualine_a = { "mode" },
                    lualine_b = {
                        "branch",
                        "diff",
                        {
                            "diagnostics",
                            symbols = { error = " ", warn = " ", info = " ", hint = "H " },
                        },
                    },
                    lualine_c = filename,
                    lualine_x = status,
                },
                options = {
                    globalstatus = true,
                    theme = {
                        inactive = status_mode(c.bg, c.muted),
                        normal = status_mode(c.accent),
                        insert = status_mode(c.green),
                        visual = status_mode(c.orange),
                        replace = status_mode(c.red),
                        command = status_mode(c.yellow),
                    },
                },
            })
        end,
    },

    -- noice.nvim
    {
        "folke/noice.nvim",
        cond = plugins["nvim.noice.nvim"],
        lazy = true,
        event = { "BufReadPre", "BufAdd", "BufNewFile" },
        dependencies = {
            { "MunifTanjim/nui.nvim" },
        },
        config = function()
            require("noice").setup({
                lsp = {
                    override = {
                        ["vim.lsp.util.convert_input_to_markdown_lines"] = true,
                        ["vim.lsp.util.stylize_markdown"] = true,
                        ["cmp.entry.get_documentation"] = plugins["nvim.nvim-cmp"],
                    },
                },
                cmdline = {
                    format = {
                        cmdline = { icon = ">" },
                        search_down = { icon = "/⌄" },
                        search_up = { icon = "/⌃" },
                        filter = { icon = "$" },
                        lua = { icon = "☾" },
                        help = { icon = "?" },
                    },
                },
                messages = {
                    enabled = true,
                    view = "mini",
                    view_search = false,
                },
                views = {
                    mini = {
                        win_options = {
                            winblend = 0,
                        },
                    },
                },
                routes = {
                    {
                        filter = {
                            find = ".*lines? --.*%--",
                        },
                        opts = { skip = true },
                    },
                },
            })
        end,
    },

    -- hlchunk.nvim
    {
        "shellRaining/hlchunk.nvim",
        cond = plugins["nvim.hlchunk.nvim"],
        lazy = true,
        event = { "BufReadPre", "BufAdd", "BufNewFile" },
        config = function()
            require("hlchunk").setup({
                chunk = {
                    enable = true,
                },
                indent = {
                    enable = true,
                },
                line_num = {
                    enable = true,
                },
            })
        end,
    },
}
