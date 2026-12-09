# AGENTS.md

This repo is a single GNU Stow package that mirrors `$HOME`. Edit files under `.config/`; stow creates the links in `~/.config`.

## Rules

- Do not add install scripts, hooks, or a component system. The host setup is documented in `SILVERBLUE.md`.
- The package root is `.files`; `stow -t ~ .` links its non-ignored contents into `$HOME`.
- Keep `README.md`, `SILVERBLUE.md`, `AGENTS.md`, and `.github` out of `$HOME` via `.stow-local-ignore`.
- Generated files stay out of git: `.config/zsh/.zsh_plugins.zsh` and zsh compdump files.
- Neovim data lives in `~/.local/share/nvim`; never edit `lazy/`. `lazy-lock.json` is generated and committed.
- zsh uses Antidote; edit `.config/zsh/.zsh_plugins.txt` for plugins, not the generated file.
- Ghostty reads `.config/ghostty/config`; the theme is vendored at `.config/ghostty/themes/vague`.

## Nvim

- Python LSP: `basedpyright` + `ruff`; no pyright/ty alongside basedpyright.
- Format on save: `ruff_organize_imports` then `ruff_format` (Python only).
- Tests: `neotest-python` + pytest, `.venv/bin/python` with `python3` fallback.
- Debug: `nvim-dap-python` with `setup("uv")`, debugpy via `uv run --with debugpy`.
- Mason installs basedpyright, ruff, stylua, tree-sitter-cli, and the NvChad servers.
- Read `.config/nvim/AGENTS.md` before changing Neovim load order or lazy-loading.

## Zsh

- `.zshenv` sets `ZDOTDIR=~/.config/zsh`; `.zshrc` sources Antidote and loads `.zsh_plugins.txt`.
- OMZ is loaded through `getantidote/use-omz`; do not add a manual `~/.local/share/oh-my-zsh` clone step.
- `PYTHON_AUTO_VRUN=true` and `PYTHON_VENV_NAME=".venv"` match uv projects.
- No mise, no `dotfiles` wrapper.

## Ghostty

- Theme is `vague`; font is `0xProto Nerd Font Mono`.
- Tabs and splits replace tmux. Keep keybinds in the config documented in `.config/ghostty/README.md`.
- Validate with `ghostty +validate-config` after changes.

## Host setup

`SILVERBLUE.md` contains the exact rpm-ostree, uv, starship, stow, font, and window-button commands.
