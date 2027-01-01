local plugins = require("core.profile").plugins

return {
    -- nvim-treesitter
    {
        "nvim-treesitter/nvim-treesitter",
        cond = plugins["nvim.nvim-treesitter"],
        -- This setup uses nvim-treesitter.configs, available on the compatibility branch.
        branch = "master",
        lazy = false,
        build = function()
            if #vim.api.nvim_list_uis() ~= 0 then
                vim.api.nvim_command([[TSUpdate]])
            end
        end,
        config = function()
            require("nvim-treesitter.configs").setup({
                highlight = {
                    enable = true,
                    disable = {},
                },
                indent = {
                    enable = true,
                    disable = {},
                },
                ensure_installed = {
                    "bash",
                    "fish",
                    "lua",
                    "rust",
                    "tsx",
                    "vimdoc",
                },
            })
        end,
    },

    -- nvim-bqf
    {
        "kevinhwang91/nvim-bqf",
        cond = plugins["nvim.nvim-bqf"],
        lazy = true,
        event = { "CursorHold", "CursorHoldI" },
    },

    -- rust.vim
    {
        "rust-lang/rust.vim",
        cond = plugins["nvim.rust.vim"],
        lazy = true,
        ft = { "rust" },
        config = function()
            vim.g.rustfmt_autosave = 1
        end,
    },

    -- satysfi.vim
    {
        "qnighy/satysfi.vim",
        cond = plugins["nvim.satysfi.vim"],
        lazy = true,
        ft = { "satyh", "saty", "satyg" },
    },

    -- copilot.vim
    {
        "github/copilot.vim",
        cond = plugins["nvim.copilot.vim"],
        lazy = true,
        event = { "InsertEnter" },
    },
}
