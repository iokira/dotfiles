local keys = require("core.profile").keys
local plugins = require("core.profile").plugins

return {
    -- gitsigns.nvim
    {
        "lewis6991/gitsigns.nvim",
        cond = plugins["nvim.gitsigns.nvim"],
        lazy = true,
        event = { "CursorHold", "CursorHoldI" },
        init = function()
            vim.keymap.set("n", keys["nvim.hunk_next"], function()
                if vim.wo.diff then
                    vim.cmd.normal({ "]c", bang = true })
                else
                    require("gitsigns").nav_hunk("next")
                end
            end, { desc = "Jump to next git hunk", silent = true })
            vim.keymap.set("n", keys["nvim.hunk_prev"], function()
                if vim.wo.diff then
                    vim.cmd.normal({ "[c", bang = true })
                else
                    require("gitsigns").nav_hunk("prev")
                end
            end, { desc = "Jump to previous git hunk", silent = true })
        end,
        config = function()
            require("gitsigns").setup({})
        end,
    },
}
