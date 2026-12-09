# AGENTS.md

This repo is a single GNU Stow package that mirrors `$HOME`. Edit files under `.config/`; stow creates the links in `~/.config`.

## Rules

- `install.py` is the only installer. Keep it stdlib-only, idempotent, and split into rpm-ostree phase 1 and post-reboot phase 2. Do not add hooks or a component system; the host setup remains documented in `SILVERBLUE.md`.
- The package root is `.files`; `stow -t ~ .` links its non-ignored contents into `$HOME`.
- Keep `README.md`, `SILVERBLUE.md`, `AGENTS.md`, `install.py`, and `.github` out of `$HOME` via `.stow-local-ignore`.
- Generated files stay out of git: `.config/zsh/.zsh_plugins.zsh` and zsh compdump files.
- Neovim data lives in `~/.local/share/nvim`; never edit `lazy/`. `lazy-lock.json` is generated and committed.
- zsh uses Antidote; edit `.config/zsh/.zsh_plugins.txt` for plugins, not the generated file.
- Ghostty reads `.config/ghostty/config`; the theme is vendored at `.config/ghostty/themes/vague`.

## Nvim

- Python LSP: `ty` + `ruff`; no basedpyright/pyright alongside ty.
- Format on save: `ruff_organize_imports` then `ruff_format` (Python only).
- Tests: `neotest-python` + pytest, `.venv/bin/python` with `python3` fallback.
- Debug: `nvim-dap-python` with `setup("uv")`, debugpy via `uv run --with debugpy`.
- Mason installs ty, ruff, stylua, tree-sitter-cli, and the NvChad servers.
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

## OpenCode

- Config lives in `.config/opencode/`: `opencode.json` (model, updates, MCP), `cli.json` (TUI theme), and `themes/vague.json`.
- TUI settings belong in `cli.json`; do not put `theme` back in `opencode.json` (V2 deprecated it).
- Playwright MCP runs `npx -y @playwright/mcp@latest --headless`; install its Chromium with `npx -y -p @playwright/mcp@latest playwright install chromium`.
- `themes/vague.json` is a V2 port generated from upstream `vague-theme/vague-opencode`; keep the filename and theme name `vague`.
- OpenCode auth, sessions, and service data live in `~/.local/share/opencode`; never commit them.
- `gh`, `uv`, `eza`, `starship`, and `bun` are rpm-ostree layers. OpenCode is the only user-level CLI install (`~/.opencode/bin`).

## Host setup

`SILVERBLUE.md` contains the exact rpm-ostree, uv, eza, starship, gh, bun, OpenCode, stow, font, and window-button commands.
