local keys = require("core.profile").keys
local plugins = require("core.profile").plugins

return {
    -- nvim-autopairs
    {
        "windwp/nvim-autopairs",
        cond = plugins["nvim.nvim-autopairs"],
        lazy = true,
        event = "InsertEnter",
        config = function()
            require("nvim-autopairs").setup({})
        end,
    },

    -- nvim-ts-autotag
    {
        "windwp/nvim-ts-autotag",
        cond = plugins["nvim.nvim-ts-autotag"],
        lazy = true,
        event = "InsertEnter",
        config = function()
            require("nvim-ts-autotag").setup()
        end,
    },

    -- nvim-surround
    -- Old text                    Command         New text
    -- surr*ound_words             ysiw)           (surround_words)
    -- *make strings               ys$"            "make strings"
    -- [delete ar*ound me!]        ds]             delete around me!
    -- remove <b>HTML t*ags</b>    dst             remove HTML tags
    -- 'change quot*es'            cs'"            "change quotes"
    -- <b>or tag* types</b>        csth1<CR>       <h1>or tag types</h1>
    -- delete(functi*on calls)     dsf             function calls
    {
        "kylechui/nvim-surround",
        cond = plugins["nvim.nvim-surround"],
        lazy = true,
        event = { "CursorHold", "CursorHoldI" },
        config = function()
            require("nvim-surround").setup()
        end,
    },

    -- Comment.nvim
    {
        "numToStr/Comment.nvim",
        cond = plugins["nvim.Comment.nvim"],
        lazy = false,
        config = function()
            require("Comment").setup({
                opleader = { line = keys["nvim.comment"] },
                toggler = { line = keys["nvim.comment_line"] },
            })
        end,
    },
}
