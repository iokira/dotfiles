# Generated from config/settings.json by ./dotfiles generate
__dotfiles_fzf='--color=fg:#dcd7ba,bg:#16161d,hl:#ffa066,fg+:#7e9cd8,bg+:#16161d,hl+:#e6c384,info:#e6c384,prompt:#7fb4ca,pointer:#7e9cd8,marker:#98bb6c,border:#9295a6'
if [[ "$FZF_DEFAULT_OPTS" != *"$__dotfiles_fzf"* ]]; then
    export FZF_DEFAULT_OPTS="$FZF_DEFAULT_OPTS $__dotfiles_fzf"
fi
unset __dotfiles_fzf
__dotfiles_log_toggle=ctrl-s
__dotfiles_log_show=ctrl-m
bindkey '^p' fzf-history-widget
bindkey '^g' fzf-cd-widget
ZSH_AUTOSUGGEST_HIGHLIGHT_STYLE='fg=#9295a6'
source "$HOMEBREW_PREFIX/share/zsh-autosuggestions/zsh-autosuggestions.zsh"
bindkey '^f' autosuggest-accept
source "$HOMEBREW_PREFIX/share/zsh-syntax-highlighting/zsh-syntax-highlighting.zsh"
ZSH_HIGHLIGHT_STYLES[command]='fg=#7e9cd8'
ZSH_HIGHLIGHT_STYLES[builtin]='fg=#7e9cd8'
ZSH_HIGHLIGHT_STYLES[alias]='fg=#7e9cd8'
ZSH_HIGHLIGHT_STYLES[unknown-token]='fg=#e46876'
ZSH_HIGHLIGHT_STYLES[single-quoted-argument]='fg=#98bb6c'
ZSH_HIGHLIGHT_STYLES[double-quoted-argument]='fg=#98bb6c'
ZSH_HIGHLIGHT_STYLES[comment]='fg=#9295a6'
