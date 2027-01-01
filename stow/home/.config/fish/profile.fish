# Generated from config/settings.json by ./dotfiles generate
set -g fish_color_normal dcd7ba
set -g fish_color_command 7e9cd8
set -g fish_color_param dcd7ba
set -g fish_color_keyword 957fb8
set -g fish_color_option 7fb4ca
set -g fish_color_quote 98bb6c
set -g fish_color_redirection e6c384
set -g fish_color_error e46876
set -g fish_color_comment 9295a6
set -g fish_color_operator 957fb8
set -g fish_color_escape ffa066
set -g fish_color_autosuggestion 9295a6
set -l __dotfiles_fzf '--color=fg:#dcd7ba,bg:#16161d,hl:#ffa066,fg+:#7e9cd8,bg+:#16161d,hl+:#e6c384,info:#e6c384,prompt:#7fb4ca,pointer:#7e9cd8,marker:#98bb6c,border:#9295a6'
if not string match -q -- "*$__dotfiles_fzf*" "$FZF_DEFAULT_OPTS"
    set -gx FZF_DEFAULT_OPTS "$FZF_DEFAULT_OPTS $__dotfiles_fzf"
end
set -g __dotfiles_log_toggle ctrl-s
set -g __dotfiles_log_show ctrl-m
bind -M default ctrl-p fzf-history-widget
bind -M insert ctrl-p fzf-history-widget
bind -M default ctrl-g fzf-cd-widget
bind -M insert ctrl-g fzf-cd-widget
