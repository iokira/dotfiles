local global = require("core.global")
local profile = require("core.profile")
local vim = vim

local createdir = function()
    local data_dir = {
        global.cache_dir .. "backup",
        global.cache_dir .. "session",
        global.cache_dir .. "swap",
        global.cache_dir .. "tags",
        global.cache_dir .. "undo",
    }
    if vim.fn.isdirectory(global.cache_dir) == 0 then
        os.execute("mkdir -p " .. global.cache_dir)
        for _, v in pairs(data_dir) do
            if vim.fn.isdirectory(v) == 0 then
                os.execute("mkdir -p " .. v)
            end
        end
    end
end

local disable_distribution_plugins = function()
    vim.g.did_install_default_menus = 1
    vim.g.did_install_syntax_menu = 1
    vim.g.loaded_syntax_completion = 1
    vim.g.loaded_spellfile_plugin = 1
    vim.g.loaded_2html_plugin = 1
    vim.g.loaded_gzip = 1
    vim.g.loaded_tar = 1
    vim.g.loaded_tarPlugin = 1
    vim.g.loaded_vimball = 1
    vim.g.loaded_vimballPlugin = 1
    vim.g.loaded_zip = 1
    vim.g.loaded_zipPlugin = 1
    vim.g.loaded_matchit = 1
    vim.g.loaded_matchparen = 1
    vim.g.loaded_sql_completion = 1
    vim.g.loaded_python3_provider = 0
    vim.g.loaded_ruby_provider = 0
    vim.g.loaded_node_provider = 0
    vim.g.loaded_perl_provider = 0
    if profile.plugins["nvim.telescope.nvim"] then
        vim.g.loaded_netrw = 1
        vim.g.loaded_netrwPlugin = 1
    end
end

local leader_map = function()
    vim.g.mapleader = profile.keys["nvim.leader"]
    vim.keymap.set({ "n", "x" }, "<Leader>", "<Nop>")
end

local function brightness(hex)
    local r, g, b = hex:match("^#(%x%x)(%x%x)(%x%x)$")
    return 299 * tonumber(r, 16) + 587 * tonumber(g, 16) + 114 * tonumber(b, 16)
end

local function set_background()
    local c = profile.colors
    vim.o.background = brightness(c.bg) > brightness(c.fg) and "light" or "dark"
    if not profile.plugins["nvim.nightfox.nvim"] then
        vim.cmd.colorscheme("default")
        vim.api.nvim_set_hl(0, "Normal", { fg = c.fg, bg = "NONE" })
        vim.api.nvim_set_hl(0, "Comment", { fg = c.muted })
        vim.api.nvim_set_hl(0, "Function", { fg = c.accent })
        vim.api.nvim_set_hl(0, "String", { fg = c.green })
        vim.api.nvim_set_hl(0, "Statement", { fg = c.purple })
    end
end

local bootstrap_lazy = function()
    local lazypath = vim.fn.stdpath("data") .. "/lazy/lazy.nvim"
    if not (vim.uv or vim.loop).fs_stat(lazypath) then
        vim.fn.system({
            "git",
            "clone",
            "--filter=blob:none",
            "https://github.com/folke/lazy.nvim.git",
            "--branch=stable",
            lazypath,
        })
    end
    vim.opt.rtp:prepend(lazypath)
    require("lazy").setup({ import = "plugins" })
end

local load_core = function()
    createdir()
    disable_distribution_plugins()
    leader_map()
    set_background()
    bootstrap_lazy()
    require("core.options")
    require("keymap")
    require("modules")
end

load_core()
