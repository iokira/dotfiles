local keys = require("core.profile").keys
local prefix = keys["nvim.pane_prefix"]

---- move

vim.keymap.set("n", keys["nvim.move_up"], '"zdd<Up>"zP')
vim.keymap.set("n", keys["nvim.move_down"], '"zdd"zp')
vim.keymap.set("v", keys["nvim.move_up"], '"zx<Up>"zP`[V`]')
vim.keymap.set("v", keys["nvim.move_down"], '"zx"zp`[V`]')

---- window

vim.keymap.set("n", keys["nvim.tab_new"], ":tabedit<CR>", { silent = true })
vim.keymap.set("n", keys["nvim.tab_close"], ":tabclose<CR>", { silent = true })
vim.keymap.set("n", prefix .. keys["pane.split_down"], ":split<CR>", { silent = true })
vim.keymap.set("n", prefix .. keys["pane.split_right"], ":vsplit<CR>", { silent = true })
vim.keymap.set("n", prefix .. keys["pane.left"], "<C-w>h", { silent = true })
vim.keymap.set("n", prefix .. keys["pane.down"], "<C-w>j", { silent = true })
vim.keymap.set("n", prefix .. keys["pane.up"], "<C-w>k", { silent = true })
vim.keymap.set("n", prefix .. keys["pane.right"], "<C-w>l", { silent = true })
vim.keymap.set("n", keys["nvim.tab_detach"], "<C-w>T", { silent = true })

---- terminal mode Esc

vim.keymap.set("t", keys["nvim.terminal_escape"], "<C-\\><C-n>")

---- disable mouse clicks

vim.keymap.set({ "n", "v" }, keys["nvim.mouse_left"], "<Nop>")
vim.keymap.set({ "n", "v" }, keys["nvim.mouse_double"], "<Nop>")
vim.keymap.set({ "n", "v" }, keys["nvim.mouse_triple"], "<Nop>")
vim.keymap.set({ "n", "v" }, keys["nvim.mouse_quadruple"], "<Nop>")
vim.keymap.set({ "n", "v" }, keys["nvim.mouse_right"], "<Nop>")

---- lsp

vim.keymap.set("n", keys["nvim.hover"], function()
    vim.lsp.buf.hover()
end, { desc = "Show hover" })
vim.keymap.set("n", keys["nvim.rename"], function()
    vim.lsp.buf.rename()
end, { desc = "Rename" })
vim.keymap.set("n", keys["nvim.diagnostic"], function()
    vim.diagnostic.open_float()
end, { desc = "Open diagnostic float" })
vim.keymap.set("n", keys["nvim.diagnostic_next"], function()
    vim.diagnostic.goto_next()
end, { desc = "Go to next diagnostic" })
vim.keymap.set("n", keys["nvim.diagnostic_prev"], function()
    vim.diagnostic.goto_prev()
end, { desc = "Go to previous diagnostic" })
vim.keymap.set("n", keys["nvim.definition"], function()
    vim.lsp.buf.definition()
end, { desc = "Go to definition" })
vim.keymap.set("n", keys["nvim.references"], function()
    vim.lsp.buf.references()
end, { desc = "Go to references" })
