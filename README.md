# dotfiles

Minimal dotfiles for Apple silicon Macs. Homebrew installs the tools and GNU Stow manages the configuration links.

## Requirements

- macOS on Apple silicon
- Git (`xcode-select --install`)
- curl

## Install

```sh
/bin/sh -c "$(curl -fsSL https://raw.githubusercontent.com/iokira/dotfiles/main/bootstrap.sh)"
```

The bootstrap script clones this repository to `~/dotfiles`, installs the packages in `Brewfile`, and links the files under `stow/home` into `$HOME`.

Set `DOTFILES_DIR` to clone elsewhere:

```sh
DOTFILES_DIR="$HOME/projects/dotfiles" /bin/sh -c "$(curl -fsSL https://raw.githubusercontent.com/iokira/dotfiles/main/bootstrap.sh)"
```

## Commands

```sh
./dotfiles plan
./dotfiles install
./dotfiles uninstall
```

- `plan` checks new links and conflicts without writing files.
- `install` installs missing Homebrew dependencies, migrates links from the old installer, and synchronizes the managed links.
- `uninstall` removes only links managed by GNU Stow. It leaves Homebrew packages and this repository untouched.

Stow leaves unrelated files in place. Resolve any conflict reported by GNU Stow, then run the command again.

Set `NO_COLOR=1` to disable colored output.

## Browser settings

After pulling this version into an existing checkout, run `./dotfiles install` once to link the new files. Run the following from the checkout.

```sh
./dotfiles config
```

Python 3.9+ (included in the Brewfile) serves the editor on a random loopback port.
Use `./dotfiles config --no-open` to print the session URL without launching a browser.
Keep that URL private. Press Ctrl+C in the terminal to stop the server.

1. Choose **配色**, **キーマップ**, or **プラグイン**. Changes stay in the browser while editing.
2. Click **差分を確認** to review the actual changes in the checkout. Resolve any errors.
3. Click **保存する** to update [config/settings.json](config/settings.json) and the generated files under `stow/home`. Save does not run package managers, commit, or push.

Open a new shell and restart affected apps. Use a fresh tmux server on first setup.
For later changes, run `tmux source-file ~/.config/tmux/tmux.conf`.

### What the editor controls

- **Colors** — Four starting palettes and ten editable colors shared by WezTerm, tmux, Neovim, Starship, fish, Zsh and fzf. The on-screen terminal is a preview. Neovim keeps its transparent background.
- **Keys** — The six `pane.*` bindings apply after WezTerm's leader, tmux's prefix, or Neovim's pane prefix. For example, moving left uses `Ctrl+J h`, `Ctrl+K h`, or `sh`. Use `C-p` for shell shortcuts and Vim notation such as `<Leader>s` in Neovim. The snippet shortcut is now `Ctrl+L` to leave `Ctrl+K` available for tmux. Validation covers managed bindings in the same mode and warns about terminal prefixes. Built-in and third-party defaults can still conflict.
- **Plugins** — Toggle the existing Neovim specs, Zsh integrations and IdeaVim extensions. The editor controls activation. Homebrew, lazy.nvim and the IDE still manage installations and dependencies. Disable Navbuddy before disabling Navic. The Treesitter spec uses the compatibility branch for its existing `configs` API.

### Editing by hand

Edit [config/settings.json](config/settings.json) and regenerate. The generated files carry a header and are checked in so shell startup has no Python dependency. Keep custom logic in the application files that load them. Changes made directly to generated files will be overwritten on regeneration.

```sh
./dotfiles generate
./dotfiles generate --check
git diff
python3 -B -m unittest discover -s tests
```

Commit the settings and generated files together. The check command exits nonzero on drift and never writes files.

## License

MIT

Copyright (c) 2021 - 2026 iokira
