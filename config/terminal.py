"""Render validated settings as native snippets for the terminal and IdeaVim."""

from string import Template


TMUX_THEME = Template("""\
set -g mode-style "fg=$bg,bg=$accent"
set -g message-style "fg=$fg,bg=$bg"
set -g message-command-style "fg=$fg,bg=$bg"
set -g pane-border-style "fg=$muted"
set -g pane-active-border-style "fg=$accent"
set -g pane-border-format "#[fg=$muted]#{?pane_active,#[fg=$accent],}#P #T"
set -g status-style "fg=$fg,bg=$bg"
set -g status-left "#[fg=$fg,bold]#{?client_prefix,#[fg=$accent],} Session: #S / "
set -g status-right "#[fg=$fg,bold]#{?client_prefix,#[fg=$accent],}/ #h "
setw -g window-status-activity-style "underscore,fg=$muted"
setw -g window-status-style "NONE,fg=$muted"
setw -g window-status-format "#[fg=$fg]#I#F #{b:pane_current_path} / "
setw -g window-status-current-format "#[fg=$accent,bold]#I#F #{b:pane_current_path} / "
""")

TMUX_ACTIONS = {
    "tmux.prefix": "send-prefix",
    "tmux.new_window": 'new-window -c "#{pane_current_path}"',
    "tmux.close_window": "confirm-before 'kill-window'",
    "tmux.previous_window": "previous-window",
    "tmux.next_window": "next-window",
    "pane.split_down": 'split-window -vc "#{pane_current_path}"',
    "pane.split_right": 'split-window -hc "#{pane_current_path}"',
    "pane.left": "select-pane -L",
    "pane.down": "select-pane -D",
    "pane.up": "select-pane -U",
    "pane.right": "select-pane -R",
    "tmux.resize_up": "resize-pane -U 5",
    "tmux.resize_down": "resize-pane -D 5",
    "tmux.resize_left": "resize-pane -L 5",
    "tmux.resize_right": "resize-pane -R 5",
    "tmux.swap_previous": "swap-pane -t -1",
    "tmux.swap_next": "swap-pane -t +1",
    "tmux.enter_copy": "copy-mode",
    "tmux.reload": "source-file ~/.config/tmux/tmux.conf",
    "tmux.copy_select": "send -X begin-selection",
    "tmux.copy_yank": "send -X copy-selection",
    "tmux.copy_down": "send -X halfpage-down",
    "tmux.copy_up": "send -X halfpage-up",
}


def tmux(colors, keys):
    # Remember only our bindings in tmux's hidden environment. Unbind all old
    # keys before assigning any new ones so a key swap works on source-file.
    clear = []
    bind = []
    for name, action in TMUX_ACTIONS.items():
        var = "DOTFILES_" + name.upper().replace(".", "_")
        table = "copy-mode-vi" if name.startswith("tmux.copy_") else "prefix"
        clear.append(f'unbind-key -q -T {table} "${var}"')
        bind.append(f"%hidden {var}='{keys[name]}'")
        bind.append(f'bind-key -T {table} "${var}" {action}')
    lines = [
        TMUX_THEME.substitute(colors),
        '%if "$DOTFILES_TMUX_PREFIX"',
        *clear,
        "%endif",
        f"set -g prefix {keys['tmux.prefix']}",
        *bind,
    ]
    return "\n".join(lines) + "\n"


def fzf(colors):
    return Template(
        "--color=fg:$fg,bg:$bg,hl:$orange,fg+:$accent,bg+:$bg,hl+:$yellow,"
        "info:$yellow,prompt:$cyan,pointer:$accent,marker:$green,border:$muted"
    ).substitute(colors)


def fish(colors, keys):
    roles = {
        "normal": "fg", "command": "accent", "param": "fg", "keyword": "purple",
        "option": "cyan", "quote": "green", "redirection": "yellow", "error": "red",
        "comment": "muted", "operator": "purple", "escape": "orange", "autosuggestion": "muted",
    }
    lines = [f"set -g fish_color_{name} {colors[role][1:]}" for name, role in roles.items()]
    lines.extend([
        f"set -l __dotfiles_fzf '{fzf(colors)}'",
        'if not string match -q -- "*$__dotfiles_fzf*" "$FZF_DEFAULT_OPTS"',
        '    set -gx FZF_DEFAULT_OPTS "$FZF_DEFAULT_OPTS $__dotfiles_fzf"',
        'end',
        f"set -g __dotfiles_log_toggle ctrl-{keys['shell.log_toggle'][-1]}",
        f"set -g __dotfiles_log_show ctrl-{keys['shell.log_show'][-1]}",
    ])
    for name in ("history", "cd"):
        for mode in ("default", "insert"):
            lines.append(f"bind -M {mode} ctrl-{keys['shell.' + name][-1]} fzf-{name}-widget")
    return "\n".join(lines) + "\n"


def zsh(colors, keys, plugins):
    lines = [
        f"__dotfiles_fzf='{fzf(colors)}'",
        'if [[ "$FZF_DEFAULT_OPTS" != *"$__dotfiles_fzf"* ]]; then',
        '    export FZF_DEFAULT_OPTS="$FZF_DEFAULT_OPTS $__dotfiles_fzf"',
        'fi',
        'unset __dotfiles_fzf',
        f"__dotfiles_log_toggle=ctrl-{keys['shell.log_toggle'][-1]}",
        f"__dotfiles_log_show=ctrl-{keys['shell.log_show'][-1]}",
        f"bindkey '^{keys['shell.history'][-1]}' fzf-history-widget",
        f"bindkey '^{keys['shell.cd'][-1]}' fzf-cd-widget",
    ]
    if plugins["zsh.zsh-autosuggestions"]:
        lines.extend([
            f"ZSH_AUTOSUGGEST_HIGHLIGHT_STYLE='fg={colors['muted']}'",
            'source "$HOMEBREW_PREFIX/share/zsh-autosuggestions/zsh-autosuggestions.zsh"',
            f"bindkey '^{keys['zsh.accept'][-1]}' autosuggest-accept",
        ])
    if plugins["zsh.zsh-syntax-highlighting"]:
        lines.append('source "$HOMEBREW_PREFIX/share/zsh-syntax-highlighting/zsh-syntax-highlighting.zsh"')
        for role, color in (
            ("command", "accent"), ("builtin", "accent"), ("alias", "accent"),
            ("unknown-token", "red"), ("single-quoted-argument", "green"),
            ("double-quoted-argument", "green"), ("comment", "muted"),
        ):
            lines.append(f"ZSH_HIGHLIGHT_STYLES[{role}]='fg={colors[color]}'")
    return "\n".join(lines) + "\n"


def ideavim(keys, plugins):
    leader = keys["ideavim.leader"]
    lines = [
        f"nnoremap {keys['ideavim.next_error']} :action GotoNextError<CR>",
        f"nnoremap {keys['ideavim.previous_error']} :action GotoPreviousError<CR>",
        'let mapleader=" "' if leader == "Space" else f'let mapleader="{leader}"',
    ]
    if plugins["ideavim.surround"]:
        lines.append("set surround")
    if plugins["ideavim.easymotion"]:
        lines.extend([
            "set easymotion",
            "map <Leader> <Plug>(easymotion-prefix)",
            f"map <Leader>{keys['ideavim.hop']} <Plug>(easymotion-bd-w)",
        ])
    return "\n".join(lines) + "\n"


def render(settings):
    colors, keys, plugins = settings["colors"], settings["keys"], settings["plugins"]
    return {
        "stow/home/.config/tmux/profile.conf": tmux(colors, keys),
        "stow/home/.config/fish/profile.fish": fish(colors, keys),
        "stow/home/.config/zsh/profile.zsh": zsh(colors, keys, plugins),
        "stow/home/.config/ideavim/profile.vim": ideavim(keys, plugins),
    }
