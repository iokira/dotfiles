"""Validate the editable profile and render native config fragments. No shell eval."""
import json
import re

import terminal


COLORS = "bg fg muted accent green orange red yellow purple cyan".split()
# Group actions by input context. Only bindings in the same context must be unique.
CONTEXTS = {
    "pane": "left down up right split_right split_down",
    "wezterm": ("fullscreen copy quick_select new_tab previous_tab next_tab "
                "resize_left resize_down resize_up resize_right zoom opacity font_size"),
    "tmux": ("prefix new_window close_window previous_window next_window "
             "resize_left resize_down resize_up resize_right swap_previous swap_next enter_copy reload"),
    "tmux.copy": "copy_select copy_yank copy_down copy_up",
    "shell": "history cd",
    "shell.log": "log_toggle log_show",
    "ideavim": "next_error previous_error",
    "nvim": ("move_up move_down tab_new tab_close tab_detach toggle_number mouse_left mouse_double "
             "mouse_triple mouse_quadruple mouse_right hover rename diagnostic diagnostic_next "
             "diagnostic_prev definition references comment comment_line hunk_next hunk_prev code_actions "
             "find_files git_files live_grep diagnostics old_files file_browser command_history hop_word navbuddy"),
    "nvim.cmp": "cmp_previous cmp_next cmp_complete cmp_close cmp_snippet cmp_confirm",
    "nvim.telescope": "telescope_close telescope_parent telescope_insert",
    "nvim.insert_picker": "telescope_delete_word",
    "nvim.terminal": "terminal_escape",
}
SCOPES = {
    name: [name.split(".")[0] + "." + action for action in actions.split()]
    for name, actions in CONTEXTS.items()
}
KEYS = {key for group in SCOPES.values() for key in group} | {
    "wezterm.leader", "zsh.accept", "ideavim.leader", "ideavim.hop", "nvim.leader", "nvim.pane_prefix",
}
PLUGINS = {"nvim." + name for name in """
    nvim-autopairs nvim-ts-autotag nvim-surround Comment.nvim formatter.nvim nvim-lint
    gitsigns.nvim nvim-treesitter nvim-bqf rust.vim satysfi.vim copilot.vim nvim-cmp
    nvim-lspconfig actions-preview.nvim telescope.nvim hop.nvim nvim-navic nvim-navbuddy
    nightfox.nvim lualine.nvim noice.nvim hlchunk.nvim
""".split()} | {"zsh.zsh-autosuggestions", "zsh.zsh-syntax-highlighting", "ideavim.surround", "ideavim.easymotion"}

CTRL = r"C-[a-z]"
ACTION = r"[a-zA-Z+<>]|Space|Up|Down|Left|Right|BSpace"
NVIM = (r"(?:[!-;=-~]|<(?:(?:[CMSA]-){0,3}(?:[A-Za-z0-9]|Left|Down|Right|Up|CR|Tab|Esc|"
        r"BS|Del|Space|Home|End|PageUp|PageDown|F[1-9]|F1[0-2])|Leader|lt|(?:[234]-)?LeftMouse|RightMouse)>)+")
SPECIAL = {
    "wezterm.leader": CTRL, "tmux.prefix": CTRL, "nvim.leader": r"[ -;=-~]",
    "ideavim.leader": r"Space|[a-zA-Z,]", "ideavim.hop": r"[a-zA-Z]",
    "nvim.pane_prefix": r"[a-zA-Z]",
}
PATTERNS = {
    "pane": r"[a-zA-Z]", "wezterm": ACTION, "tmux": ACTION + "|" + CTRL,
    "shell": CTRL, "zsh": CTRL, "ideavim": r"[a-zA-Z]{1,3}", "nvim": NVIM,
}


def exact_fields(value, expected, section):
    if not isinstance(value, dict):
        raise ValueError(f"{section} はオブジェクトで指定してください")
    difference = set(expected) ^ set(value)
    if difference:
        raise ValueError(f"{section} の項目を確認してください: {', '.join(sorted(difference))}")


def validate(settings):
    exact_fields(settings, ["colors", "keys", "plugins"], "settings")
    colors, keys, plugins = (settings[name] for name in ("colors", "keys", "plugins"))
    exact_fields(colors, COLORS, "colors")
    exact_fields(keys, KEYS, "keys")
    exact_fields(plugins, PLUGINS, "plugins")
    for name, value in colors.items():
        if not isinstance(value, str) or not re.fullmatch("#[a-fA-F0-9]{6}", value):
            raise ValueError(f"{name}: #RRGGBB 形式で入力してください")
    for name, value in plugins.items():
        if not isinstance(value, bool):
            raise ValueError(f"{name}: true または false を指定してください")
    if plugins["nvim.nvim-navbuddy"] and not plugins["nvim.nvim-navic"]:
        raise ValueError("nvim.nvim-navbuddy を使用するには nvim.nvim-navic が必要です")
    for name, value in keys.items():
        pattern = SPECIAL.get(name, PATTERNS[name.split(".")[0]])
        if not isinstance(value, str) or len(value) > 32 or not re.fullmatch(pattern, value):
            raise ValueError(f"{name}: キーの形式を確認してください")
    return check_bindings(keys, plugins)


def check_bindings(keys, plugins):
    warnings = []
    outer = {keys[key]: key for key in ("wezterm.leader", "tmux.prefix")}
    if len(outer) != 2:
        raise ValueError("wezterm.leader と tmux.prefix には別のキーを指定してください")
    for context, names in SCOPES.items():
        if context == "pane":
            continue
        bindings = {name: keys[name] for name in names}
        if context in ("tmux", "wezterm", "nvim"):
            prefix = keys["nvim.pane_prefix"] if context == "nvim" else ""
            bindings.update({name: prefix + keys[name] for name in SCOPES["pane"]})
        if context == "shell" and plugins["zsh.zsh-autosuggestions"]:
            bindings["zsh.accept"] = keys["zsh.accept"]
        if context == "ideavim" and plugins["ideavim.easymotion"]:
            bindings["ideavim.hop"] = keys["ideavim.leader"] + keys["ideavim.hop"]
        seen = {}
        for name, key in bindings.items():
            key = key.replace("<Leader>", keys["nvim.leader"]).replace("<Space>", " ")
            key = re.sub(r"<C-([A-Z])>", lambda m: f"<C-{m[1].lower()}>", key)
            if key in seen:
                raise ValueError(f"{seen[key]} と {name} のキーが重複しています ({key})")
            seen[key] = name
            ctrl = key.strip("<>")
            if ctrl in outer and name != outer[ctrl] and context != "wezterm":
                if context.startswith("tmux") and outer[ctrl] == "tmux.prefix":
                    continue
                if context == "nvim.cmp" and not plugins["nvim.nvim-cmp"]:
                    continue
                warnings.append(f"{name} ({ctrl}) は {outer[ctrl]} が先に受け取る可能性があります")
    return warnings


def lua_profile(settings, app):
    """All allowed strings are printable ASCII, so JSON's quoted strings are valid Lua."""
    lines = ["return {"]
    for section, fields in settings.items():
        if section == "plugins" and app == "wezterm":
            continue
        lines.append(f"    {section} = {{")
        for name, value in fields.items():
            if section == "colors" or name.startswith((app + ".", "pane.")):
                lines.append(f'        ["{name}"] = {json.dumps(value)},')
        lines.append("    },")
    return "\n".join(lines + ["}", ""])


def render(settings):
    validate(settings)
    colors = settings["colors"]
    outputs = terminal.render(settings)
    for app in ("wezterm", "nvim"):
        outputs[f"stow/home/.config/{app}/lua/core/profile.lua"] = lua_profile(settings, app)
    outputs["stow/home/.config/starship.toml"] = "\n".join(
        f"[{module}]\nstyle = 'bold {colors[role]}'\n"
        for module, role in (("directory", "accent"), ("git_branch", "red"), ("cmd_duration", "orange"))
    )
    for path, content in outputs.items():
        comment = "--" if path.endswith(".lua") else '"' if path.endswith(".vim") else "#"
        outputs[path] = f"{comment} Generated from config/settings.json by ./dotfiles generate\n{content}"
    return outputs
