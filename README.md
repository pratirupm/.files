# .files

Personal Fedora Silverblue dotfiles: Python-first Mitos, zsh, Ghostty, and OpenCode, installed with GNU Stow.

The repo is one stow package that mirrors `$HOME`. `install.py` is the only installer; there are no hooks or component system.

## Layout

```text
.files/
├── install.py      phased Silverblue setup script
├── .zshenv
├── .gitconfig
├── .fonts/        0xProto Nerd Fonts
├── .config/
│   ├── mitos/      Helix fork, Vague theme, Python (ty + ruff)
│   ├── zsh/        Antidote + Oh My Zsh, Python/uv
│   ├── ghostty/    Vague theme, tabs and splits
│   ├── opencode/   Playwright browser MCP, Vague theme
│   └── starship.toml
├── .local/
│   ├── bin/playwright-mcp
│   └── share/nautilus-python/extensions/
│       └── ghostty.py
├── README.md
├── SILVERBLUE.md   full fresh-machine guide
└── AGENTS.md
```

## Quick start

```sh
git clone https://github.com/pratirupm/.files.git ~/.files
cd ~/.files

python3 install.py        # phase 1: COPRs and rpm-ostree
systemctl reboot
cd ~/.files && python3 install.py   # phase 2: OpenCode, Mitos, stow, shell, Python tools
```

`install.py` is idempotent and stops after phase 1 so the rpm-ostree deployment can apply. Use `python3 install.py --dry-run` to inspect every command first.

Manual stow:

```sh
mkdir -p ~/.config/mitos ~/.config/opencode/themes ~/.local/bin ~/.local/share/nautilus-python/extensions
stow -n -v -t ~ .   # dry run
stow -v -t ~ .      # apply
```

That links:

```text
~/.zshenv               -> .files/.zshenv
~/.gitconfig            -> .files/.gitconfig
~/.fonts                -> .files/.fonts
~/.config/mitos/config.toml -> .files/.config/mitos/config.toml
~/.config/mitos/languages.toml -> .files/.config/mitos/languages.toml
~/.config/mitos/themes  -> .files/.config/mitos/themes
~/.config/zsh           -> .files/.config/zsh
~/.config/ghostty       -> .files/.config/ghostty
~/.config/opencode/opencode.json -> .files/.config/opencode/opencode.json
~/.config/opencode/cli.json      -> .files/.config/opencode/cli.json
~/.config/opencode/themes/vague.json -> .files/.config/opencode/themes/vague.json
~/.config/starship.toml -> .files/.config/starship.toml
~/.local/bin/playwright-mcp -> .files/.local/bin/playwright-mcp
```

Unstow with:

```sh
cd ~/.files
stow -D -v -t ~ .
```

## Fresh machine

See [SILVERBLUE.md](SILVERBLUE.md) for Helium, Ghostty, OpenCode, Mitos, Firefox removal, uv, eza, starship, gh, bun, zsh, stow, fonts, and window buttons.

## Config docs

- [Mitos](.config/mitos/README.md) — Vague theme, Python LSP and formatting.
- [zsh](.config/zsh/README.md) — Antidote, OMZ, Python/uv.
- [Ghostty](.config/ghostty/README.md) — vague theme, tabs, splits, keybinds.
- [OpenCode](.config/opencode/README.md) — Playwright browser MCP, Vague theme.

## Notes

- `stow -t ~ .` treats this repo root as one package. `.stow-local-ignore` keeps `README.md`, `SILVERBLUE.md`, `AGENTS.md`, `install.py`, and `.github` out of `$HOME`.
- Antidote writes `.zsh_plugins.zsh` inside `.config/zsh`; it is gitignored.
- Mitos config is stowed from `.config/mitos`; uv tools and LSPs live in `~/.local`, not in this repo.
- OpenCode auth, sessions, and service data live in `~/.local/share/opencode`, not in this repo.
- `gh`, `uv`, `eza`, `starship`, and `bun` are rpm-ostree layers. OpenCode (`~/.opencode/bin`) and Mitos (`~/.local/share/mitos`) are user-level installs; `ty`, `ruff`, and the HTML/CSS language servers live in `~/.local/bin`.
- The old `.files` component system and its Go/Rust/tmux configs are gone; history is still in git.
