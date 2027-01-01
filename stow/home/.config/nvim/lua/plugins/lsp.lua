local keys = require("core.profile").keys
local plugins = require("core.profile").plugins

return {
    -- nvim-cmp
    {
        "hrsh7th/nvim-cmp",
        cond = plugins["nvim.nvim-cmp"],
        lazy = true,
        event = { "InsertEnter", "CmdLineEnter" },
        dependencies = {
            { "hrsh7th/cmp-nvim-lsp" },
            { "hrsh7th/cmp-buffer" },
            { "hrsh7th/cmp-path" },
            { "hrsh7th/cmp-cmdline" },
            { "hrsh7th/cmp-vsnip" },
            { "hrsh7th/vim-vsnip" },
            { "onsails/lspkind.nvim" },
            { "L3MON4D3/LuaSnip" },
            { "saadparwaiz1/cmp_luasnip" },
            { "hrsh7th/cmp-nvim-lsp-signature-help" },
            { "ray-x/cmp-treesitter" },
        },
        config = function()
            vim.opt.completeopt = "menu,menuone,noselect"
            local cmp = require("cmp")
            local lspkind = require("lspkind")
            local luasnip = require("luasnip")
            if plugins["nvim.nvim-autopairs"] then
                local cmp_autopairs = require("nvim-autopairs.completion.cmp")
                cmp.event:on("confirm_done", cmp_autopairs.on_confirm_done())
            end
            cmp.setup({
                snippet = {
                    expand = function(args)
                        luasnip.lsp_expand(args.body)
                    end,
                },
                window = {
                    completion = cmp.config.window.bordered(),
                    documentation = cmp.config.window.bordered(),
                },
                mapping = cmp.mapping.preset.insert({
                    [keys["nvim.cmp_previous"]] = cmp.mapping.select_prev_item(),
                    [keys["nvim.cmp_next"]] = cmp.mapping.select_next_item(),
                    [keys["nvim.cmp_complete"]] = cmp.mapping.complete(),
                    [keys["nvim.cmp_close"]] = cmp.mapping.close(),
                    [keys["nvim.cmp_snippet"]] = cmp.mapping(function(fallback)
                        if luasnip.expand_or_jumpable() then
                            luasnip.expand_or_jump()
                        else
                            fallback()
                        end
                    end, { "i", "s" }),
                    [keys["nvim.cmp_confirm"]] = cmp.mapping.confirm({
                        behavior = cmp.ConfirmBehavior.Replace,
                        select = true,
                    }),
                }),
                sources = cmp.config.sources({
                    { name = "nvim_lsp" },
                    { name = "path" },
                    { name = "vsnip" },
                    { name = "nvim_lsp_signature_help" },
                    { name = "treesitter" },
                }, {
                    { name = "buffer" },
                    { name = "luasnip" },
                }),
                formatting = {
                    format = lspkind.cmp_format({
                        mode = "symbol_text",
                        maxwidth = 50,
                        ellipsis_char = "...",
                    }),
                },
            })
            cmp.setup.cmdline({ "/", "?" }, {
                mapping = cmp.mapping.preset.cmdline(),
                sources = {
                    { name = "buffer" },
                },
            })
            cmp.setup.cmdline(":", {
                mapping = cmp.mapping.preset.cmdline(),
                sources = cmp.config.sources({
                    { name = "path" },
                }, {
                    {
                        name = "cmdline",
                        option = {
                            ignore_cmds = { "Man", "!" },
                        },
                    },
                }),
            })
            local snip = luasnip.snippet
            local text = luasnip.text_node
            local insert = luasnip.insert_node
            luasnip.add_snippets(nil, {
                cpp = {
                    snip({
                        trig = "std",
                    }, {
                        text({ "#include <bits/stdc++.h>", "using namespace std;", "" }),
                        insert(0),
                    }),
                },
            })
        end,
    },

    -- nvim-lspconfig + mason
    {
        "neovim/nvim-lspconfig",
        cond = plugins["nvim.nvim-lspconfig"],
        lazy = true,
        event = { "CursorHold", "CursorHoldI" },
        dependencies = {
            { "williamboman/mason.nvim" },
            {
                "williamboman/mason-lspconfig.nvim",
                config = function()
                    require("mason").setup({
                        ui = {
                            border = "single",
                        },
                    })
                    require("mason-lspconfig").setup({
                        automatic_enable = true,
                        ensure_installed = {
                            "lua_ls",
                            "rust_analyzer",
                            "ts_ls",
                        },
                    })
                end,
            },
        },
    },

    -- actions-preview.nvim
    {
        "aznhe21/actions-preview.nvim",
        cond = plugins["nvim.actions-preview.nvim"],
        lazy = true,
        -- Keep a supported preview backend when Telescope and Noice are both off.
        dependencies = { "MunifTanjim/nui.nvim" },
        init = function()
            vim.keymap.set({ "v", "n" }, keys["nvim.code_actions"], function()
                require("actions-preview").code_actions()
            end, { desc = "Preview code actions" })
        end,
    },
}
