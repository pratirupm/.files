# AGENTS.md

This repo is a single GNU Stow package that mirrors `$HOME`. Edit files under `.config/`; stow creates the links in `~/.config`.

## Rules

- `install.py` is the only installer. Keep it stdlib-only, idempotent, and split into rpm-ostree phase 1 and post-reboot phase 2. Do not add hooks or a component system; the host setup remains documented in `SILVERBLUE.md`.
- The package root is `.files`; `stow -t ~ .` links its non-ignored contents into `$HOME`.
- Keep `README.md`, `SILVERBLUE.md`, `AGENTS.md`, `install.py`, and `.github` out of `$HOME` via `.stow-local-ignore`.
- Generated files stay out of git: `.config/zsh/.zsh_plugins.zsh` and zsh compdump files.
- Mitos state lives in `~/.local/state/mitos`; never commit it.
- zsh uses Antidote; edit `.config/zsh/.zsh_plugins.txt` for plugins, not the generated file.
- Ghostty reads `.config/ghostty/config`; the theme is vendored at `.config/ghostty/themes/vague`.

## Mitos

- Config lives in `.config/mitos/`: `config.toml` selects the Vague theme and display/keymap preferences, `languages.toml` configures Python and prose wrapping, and `themes/vague.toml` is the upstream Helix port.
- Python stays minimal: `ty` + `ruff` LSP, ruff import sorting and formatting on save. Do not port the old Neovim test or debug plugins.
- `ty` and `ruff` come from `uv tool install`, not Mason. The HTML/CSS servers come from `npm install -g --prefix ~/.local vscode-langservers-extracted`. Mitos must work without Neovim installed.
- Keep `Tab`/`Shift-Tab` buffer cycling, `Alt-j`/`Alt-k` line moves, `x`/`X` line selection, `Ctrl-Space`/`Backspace` expand/shrink, relative numbers, the 80-column ruler, and whitespace markers in `config.toml`.
- `themes/vague.toml` is vendored from `vague-theme/vague-helix`; keep the filename and theme name `vague`.
- Check with `ms --health python`, `ms --health html`, and `ms --health css` after changing config.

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
- Playwright MCP runs through `.local/bin/playwright-mcp`, which passes the Chromium build from `~/.cache/ms-playwright` to `npx -y @playwright/mcp@latest --headless`. Install Chromium with `npx -y -p @playwright/mcp@latest playwright install chromium`.
- `themes/vague.json` is a V2 port generated from upstream `vague-theme/vague-opencode`; keep the filename and theme name `vague`.
- OpenCode auth, sessions, and service data live in `~/.local/share/opencode`; never commit them.
- `gh`, `uv`, `eza`, `starship`, and `bun` are rpm-ostree layers. OpenCode (`~/.opencode/bin`) and Mitos (`~/.local/share/mitos`) are user-level installs.

## Host setup

`SILVERBLUE.md` contains the exact rpm-ostree, uv, eza, starship, gh, bun, OpenCode, Mitos, stow, font, and window-button commands.
